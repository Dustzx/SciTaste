#!/usr/bin/env python3
"""Check a proposed turn boundary. No experiment, process, network or file side effects."""

import argparse
import hashlib
import json
import stat
from pathlib import Path

# The caller classifies facts from the original plan. Never infer permission or
# absence of work from a job status, directory contents, or a free device.
NEXT = {
    "urgent": "handle_event",  # imminent release, failure or decision
    "unknown": "verify_original",  # outcome/authority uncertain, never resend
    "ready": "execute",
    "local": "resolve_prerequisite",
    "active": "wait_and_recheck",
    "queue": "wait_and_recheck",
}
HARD = {"approval", "external", "limit"}


def text(value):
    if not value.strip():
        raise argparse.ArgumentTypeError("Supply a concrete fact or source")
    return value.strip()


def decide(args):
    def result(action, detail, end=False):
        return dict(may_finish=end, action=action, basis=detail)

    if args.stop:
        return result("respect_user_boundary", args.stop, True)
    if args.mode == "readonly":
        return result("report_only", "No execution requested", True)
    follow = list(args.follow_through)
    # A training exit discharges only training. Keep each evaluation attached
    # to its own run, even if a different track already has an endpoint.
    training = {}
    evaluations = {}
    for rows, dest, extra in (
        (args.training, training, {"complete"}),
        (args.evaluation, evaluations, {"verified", "training-only"}),
    ):
        for run, state, basis in rows:
            if run in dest or state not in NEXT.keys() | HARD | extra:
                return result("reconcile_training", [run, state])
            dest[run] = state
            if state not in extra:
                follow.append([state, run, basis])
    orphaned = sorted(evaluations.keys() - training.keys())
    if orphaned:
        return result("reconcile_training", orphaned)
    missing_eval = sorted(
        run for run, state in training.items() if state == "complete" and run not in evaluations
    )
    if missing_eval:
        follow.extend(
            ["unknown", run, "Check evaluation scope and outputs"] for run in missing_eval
        )
    checks = [row for row in follow if row[0] in ("verified", "endpoint")]
    pending = args.need + [row for row in follow if row not in checks]
    for state, task, _evidence in pending:
        if state not in NEXT and state not in HARD:
            return result("review_missing_state", [state, task])
    # A delegated implementation choice cannot justify ending a turn.
    decisions = {}
    for step, status, source in args.approval:
        if step in decisions or status not in ("granted", "delegated", "pending", "restricted"):
            return result("reconcile_authority", step)
        decisions[step] = (status, source)
    for kind, step, _basis in pending:
        if kind == "approval" and decisions.get(step, ("",))[0] in ("granted", "delegated"):
            pending.append(["ready", step, decisions[step][1]])
    for state, action in NEXT.items():
        items = [[task, evidence] for kind, task, evidence in pending if kind == state]
        if items:
            if state == "unknown" and missing_eval:
                return result("inspect_evaluation", items)
            if action == "wait_and_recheck":
                # One window across all in-flight items. Choose the earliest
                # intervention point after considering all ETAs and deadlines.
                items = [[t, e] for k, t, e in pending if k in ("active", "queue")]
                if not args.window:
                    return result("estimate_or_verify_wait", items)
                return result(action, dict(items=items, window=args.window))
            return result(action, items)
    # Each tracked decision needs a current disposition, even when a peer
    # has reached its endpoint or hit a hard constraint.
    covered = {name for state, name, _ in follow if state in HARD or state == "endpoint"}
    # A stopping rule may close a single intervention while the requested
    # outcome is still missing. Keep that outcome separate from its branches.
    for target, gap in args.unmet:
        if not any(state in HARD and task == target for state, task, _ in follow):
            return result("inspect_remaining_outcome", dict(target=target, gap=gap))
    missing = sorted(set(args.track) - covered)
    if missing:
        return result("inspect_open_decisions", missing)
    if pending:
        if not args.alternatives:
            return result("check_independent_paths", pending)
        unchecked = [
            step for kind, step, _ in pending if kind == "approval" and step not in decisions
        ]
        if unchecked:
            return result("verify_authority_and_request_if_needed", unchecked)
        # Past checks can verify a handoff, but only a blocked next action
        # explains why the current turn cannot advance the decision.
        if not any(row[0] in HARD for row in follow):
            return result(
                "inspect_current_step",
                dict(
                    goal=args.goal,
                    blockers=pending,
                    question="What can still change the next decision using"
                    " authorized inputs this turn?",
                ),
            )
        return result(
            "report_blocked",
            dict(blockers=pending, decisions=decisions, checked=args.alternatives, verified=checks),
            True,
        )
    if args.accepted:
        if not checks:
            return result("inspect_follow_through", dict(goal=args.goal, claimed=args.accepted))
        # Closing one branch does not certify the original task. Match a full
        # line of the original, locally pinned request, not a caller's new title.
        if args.accepted[0] != args.goal or not args.origin:
            return result(
                "recover_original_goal", "Use the full original goal and initial source digest"
            )
        path, digest = args.origin
        try:
            p = Path(path)
            if not stat.S_ISREG(p.stat().st_mode) or p.stat().st_size > 2**20:
                return result("recover_original_goal", "Use a short local request excerpt")
            raw = p.read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                return result("recheck_goal_change", "Source changed since request capture")
            lines = raw.decode("utf-8").splitlines()
        except (OSError, UnicodeError, ValueError):
            return result("recover_original_goal", "Cannot verify the request source")
        if args.goal not in (line.strip() for line in lines):
            return result(
                "recover_original_goal", "Do not substitute a phase for the original endpoint"
            )
        if not any(row[0] == "endpoint" for row in checks):
            return result("inspect_open_decisions", [args.goal])
        return result("report_accepted", dict(accepted=args.accepted, verified=checks), True)
    return result(
        "reopen_goal", "Identify the next discriminating step or supply acceptance evidence"
    )


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--mode", choices=["continue", "readonly"], default="continue")
    p.add_argument(
        "--goal", required=True, type=text, help="User-agreed outcome, not a self-chosen milestone"
    )
    p.add_argument("--stop", type=text, help="Actual user stop or change of task")
    p.add_argument(
        "--track",
        action="append",
        default=[],
        type=text,
        metavar="ID",
        help="Repeat for each in-scope decision, e.g. --track A --follow-through"
        ' ready A "verify candidate on held-out inputs"',
    )
    stages = ", ".join(list(NEXT) + sorted(HARD))
    p.add_argument(
        "--unmet",
        nargs=2,
        action="append",
        default=[],
        type=text,
        metavar=("TARGET", "GAP"),
        help="An unresolved requested result and its evidence gap. Check actions"
        " for the result separately from a closed branch.",
    )
    p.add_argument(
        "--training",
        nargs=3,
        action="append",
        default=[],
        type=text,
        metavar=("ID", "STATE", "BASIS"),
        help="One row per training run: complete (requires --evaluation), " + stages,
    )
    p.add_argument(
        "--evaluation",
        nargs=3,
        action="append",
        default=[],
        type=text,
        metavar=("ID", "STATE", "BASIS"),
        help="Match training ID: verified (scored), training-only (explicit scope), " + stages,
    )
    p.add_argument(
        "--need",
        nargs=3,
        action="append",
        default=[],
        type=text,
        metavar=("STATE", "STEP", "BASIS"),
        help=", ".join(list(NEXT) + sorted(HARD)),
    )
    p.add_argument(
        "--follow-through",
        nargs=3,
        action="append",
        default=[],
        type=text,
        metavar=("STATE", "NEXT_STEP", "EVIDENCE"),
        help="Immediate next action this turn (a --need state), verified past"
        " work, or agreed endpoint. A blocked report requires a concrete blocked next action.",
    )
    p.add_argument(
        "--approval",
        nargs=3,
        action="append",
        default=[],
        type=text,
        metavar=("STEP", "STATUS", "BASIS"),
        help="Reconcile each approval with latest scope: granted, delegated, pending or restricted",
    )
    p.add_argument("--window", nargs=2, type=text, metavar=("ETA_BASIS", "NEXT_EVENT"))
    p.add_argument(
        "--origin",
        nargs=2,
        type=text,
        metavar=("GOAL_FILE", "INITIAL_SHA256"),
        help="Local UTF-8 original request or objective excerpt for a success claim",
    )
    p.add_argument("--accepted", nargs=2, type=text, metavar=("AGREED_BOUNDARY", "RESULT_EVIDENCE"))
    p.add_argument(
        "--alternatives", type=text, help="Independent paths actually checked and why unavailable"
    )
    args = p.parse_args()
    verdict = decide(args)
    print(json.dumps(dict(goal=args.goal, **verdict), ensure_ascii=False))
    return 0 if verdict["may_finish"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
