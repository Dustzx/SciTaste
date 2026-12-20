"""Private, synthetic examples only. Exercises the shared projection and import boundary."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import interaction as it
import paper_figures as papers
import taste_profile as tp
import taste_workflow as tw


class TasteProjection(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        for ctx in (
            patch.object(tw, "STORE", folder),
            patch.dict(os.environ, CODEX_THREAD_ID="test-thread"),
        ):
            ctx.start()
            self.addCleanup(ctx.stop)
        self.owner = tw.owner_id("0" * 64)
        self.other = tw.owner_id("1" * 64)
        self.file = folder / "deck.json"
        (folder / "img.png").write_bytes(b"\x89PNG\r\n\x1a\nhello")
        self.file.write_text(
            json.dumps(
                dict(
                    project_id="test",
                    stage="figure",
                    scope="method",
                    title="test",
                    cards=[
                        dict(
                            title="source",
                            url="https://example.org/",
                            insight="layout",
                            venue="fixture",
                            traits=["contrast"],
                            figure="1",
                            asset_path="img.png",
                        )
                    ],
                )
            )
        )
        self.rule = dict(
            revision=0,
            action="save",
            project_id="test",
            stages=["writing", "figure"],
            dimension="视觉设计",
            direction="keep",
            rule="contrast",
        )

    def choice(self, **changes):
        rid = it.create(self.file)["id"]
        v = it.view(self.owner, rid)
        payload = dict(
            id=rid,
            revision=v["revision"],
            deck_sha=v["deck_sha"],
            action="done",
            reuse=True,
            selected=[v["cards"][0]["id"]],
        )
        it.submit(self.owner, {**payload, **changes})
        return payload

    def test_historical_review_requires_explicit_promotion(self):
        record = dict(
            owner_id=self.owner,
            version=1,
            items=[
                dict(
                    title="Check",
                    rule="candidate",
                    dimension="视觉设计",
                    stages=["figure"],
                    quotes=[dict(date="2026-01-01", project="a", quote="private")],
                )
            ],
        )
        path = tw._owner(self.owner) / "history-drafts.json"
        tw._atomic(path, record)
        tw._atomic(tw._owner(self.other) / "history-drafts.json", record)
        self.assertEqual(tp.profile(self.other)["history"], [])
        before = tw.context(self.owner, "test", "figure", "method")
        self.assertNotIn("private", before["prompt"])
        self.assertFalse(tp.evidence(self.owner))
        sid = tp.profile(self.owner)["history"][0]["source"]
        d = dict(self.rule, source=sid, source_revision=1)
        with self.assertRaises(tw.TasteError):
            tp.mutate(self.other, d)
        tp.mutate(self.owner, dict(action="hide-draft", revision=0, source=sid))
        with self.assertRaises(tw.TasteError):
            tp.mutate(self.owner, dict(d, revision=1))
        tp.mutate(self.owner, dict(action="restore-draft", revision=1, source=sid))
        tp.mutate(self.owner, dict(d, revision=2))
        self.assertEqual(
            tp.match(self.owner, "test", "figure")["rules"][0]["rule"], d["rule"]
        )
        self.assertIsNone(tp.match(self.owner, "another", "figure"))
        record["items"][0]["rule"] = "version 2"
        tw._atomic(path, record)
        self.assertTrue(tp.profile(self.owner)["rules"][0]["stale"])
        self.assertEqual(before, tw.context(self.owner, "test", "figure", "method"))

    def test_pattern_confirmation_and_staleness(self):
        a = self.choice()
        self.choice(reuse=False)
        self.assertFalse(tp.profile(self.owner)["patterns"])
        self.choice()
        self.assertFalse(tp.match(self.owner, "test", "writing"))
        self.assertEqual(tp.profile(self.other)["patterns"], [])
        p = tp.profile(self.owner)["patterns"][0]
        self.assertTrue(p["suggested"])
        self.assertEqual(len(p["sources"]), 2)
        tp.mutate(self.owner, dict(self.rule, pattern=p["key"]))
        self.assertFalse(tp.profile(self.owner)["patterns"])
        self.assertEqual(
            it.wait(a["id"], 0, 0)["personal_profile"]["rules"][0]["rule"], "contrast"
        )
        self.assertIn(
            "personal_profile", tw.context(self.owner, "test", "writing", "abstract")
        )
        for owner, project, stage in [
            (self.other, "test", "writing"),
            (self.owner, "other", "figure"),
            (self.owner, "test", "idea"),
        ]:
            self.assertIsNone(tp.match(owner, project, stage))
        it.submit(self.owner, dict(a, revision=2, action="withdrawn"))
        self.assertTrue(tp.profile(self.owner)["rules"][0]["stale"])
        self.assertNotIn(
            "personal_profile", tw.context(self.owner, "test", "writing", "abstract")
        )
        with self.assertRaises(tw.TasteError):
            tp.mutate(self.owner, dict(self.rule, revision=1, pattern=p["key"]))

    def test_reflection_is_not_consent(self):
        a = self.choice(reuse=False)
        suggestion = dict(
            title="compare",
            observation="two columns",
            apply="group",
            source=a["selected"][0],
        )
        f = self.file.with_name("suggestions.json")
        f.write_text(json.dumps(dict(selected=a["selected"], suggestions=[suggestion])))
        it.reflect(f, a["id"], 2)
        self.assertFalse(tp.evidence(self.owner))
        ref = it.view(self.owner, a["id"])["reflection"]
        it.submit(
            self.owner,
            dict(
                a,
                revision=2,
                action="refine",
                reflection_sha=ref["sha"],
                votes={ref["suggestions"][0]["key"]: "avoid"},
            ),
        )
        self.assertEqual(tp.evidence(self.owner)[0]["direction"], "avoid")
        self.assertEqual(it.wait(a["id"], 0, 2)["event"]["selected"], a["selected"])
        with self.assertRaises(tw.TasteError):
            it.reflect(f, a["id"], 2)
        tp.mutate(self.owner, dict(self.rule, source=a["id"], source_revision=3))
        it.submit(self.owner, dict(a, revision=3, note="revised"))
        self.assertIsNone(tp.match(self.owner, "test", "figure"))

    def test_conflict_revisions_and_removal(self):
        tp.mutate(self.owner, dict(self.rule, project_id="*", stages=list(tw.STAGES)))
        for s in tw.STAGES:
            self.assertTrue(tp.match(self.owner, "other", s))
        with self.assertRaises(tw.TasteError):
            tp.mutate(self.owner, self.rule)
        m = tp.mutate(
            self.owner, dict(self.rule, revision=1, direction="avoid", rule="CONTRAST")
        )
        self.assertEqual(tp.match(self.owner, "test", "figure")["rules"], [])
        tp.mutate(
            self.owner, dict(action="remove", id=m["rules"][-1]["id"], revision=2)
        )
        self.assertEqual(len(tp.match(self.owner, "test", "figure")["rules"]), 1)

    def test_stage_feedback_sources(self):
        for n, stage in enumerate(["method", "report"]):
            pack = tw.import_pack(
                dict(
                    project_id="test",
                    stage=stage,
                    scope="detail",
                    title="task",
                    pack_id="demo" + str(n),
                    prompt="Two candidate ideas",
                    provenance=dict(
                        kind="session_agent", source="fixture", version="v1"
                    ),
                    references=[
                        dict(id="r", title="ref", content="diagram", source="fixture")
                    ],
                    candidates=[
                        dict(
                            id=x,
                            title=x,
                            content="content " + x,
                            source="test",
                            difference=x,
                        )
                        for x in ["left", "right"]
                    ],
                )
            )
            rr = tw.mutate(self.owner, "start", {"pack_sha256": pack["pack_sha256"]})
            params = dict(
                round_id=rr["round_id"],
                expected_revision=rr["revision"],
                pack_sha256=pack["pack_sha256"],
                decision="select",
                selected_ids=["left"],
                preference="Start with a counterexample",
            )
            rr = tw.mutate(self.owner, "feedback", params)
        p = tp.profile(self.owner)["patterns"][0]
        self.assertEqual(p["stages"], ["method", "report"])
        m = tp.mutate(self.owner, dict(self.rule, rule=p["rule"], pattern=p["key"]))
        self.assertEqual(m["rules"][0]["source"]["origin"], "round")
        task = tw.mutate(
            self.owner,
            "next",
            dict(round_id=rr["round_id"], expected_revision=rr["revision"]),
        )
        tw.mutate(
            self.owner,
            "feedback",
            dict(
                params,
                expected_revision=rr["revision"],
                decision="withdraw",
                selected_ids=[],
            ),
        )
        self.assertIsNone(tp.match(self.owner, "test", "writing"))
        self.assertNotEqual(
            task["generation_context"]["context_sha256"],
            tw.context(self.owner, "test", "report", "detail")["context_sha256"],
        )

    def test_import_sources_and_binding(self):
        for url in [
            "https://127.0.0.1/a",
            "https://arxiv.org@localhost/abs/2401.12345",
            "https://openreview.net/forum?id=../",
            "https://aclanthology.org/../../secret",
            "file:///home/user/p.pdf",
        ]:
            with self.assertRaises(tw.TasteError):
                papers.canonical(url)
        for url in [
            "arxiv.org/abs/2401.12345v2",
            "openreview.net/forum?id=Abc_def",
            "openaccess.thecvf.com/content/CVPR2024/html/A_Paper_CVPR_2024_paper.html",
            "aclanthology.org/2025.test.1/",
            "proceedings.neurips.cc/paper_files/paper/2023/hash/"
            + "0" * 32
            + "-Abstract-Conference.html",
        ]:
            self.assertTrue(
                papers.canonical("https://" + url)[0].startswith("https://")
            )
        _, cards = it.load_cards(self.file)
        with (
            patch.object(papers, "download", return_value=b"example"),
            patch.object(papers, "extract", return_value=cards),
        ):
            scan = papers.scan(self.owner, dict(url="https://arxiv.org/pdf/2401.12345"))
        d = dict(
            project_id="test",
            stage="figure",
            scope="method",
            title="source",
            token=scan["token"],
            chosen=[cards[0]["id"]],
        )
        with self.assertRaises(tw.TasteError):
            papers.attach(self.other, d)
        with self.assertRaises(tw.TasteError):
            papers.attach(self.owner, dict(d, chosen=["other"]))
        rid = papers.attach(self.owner, d)["id"]
        v = it.view(self.owner, rid)
        self.assertFalse(v["agent_linked"])
        self.assertEqual(v["state"], "open")
        self.assertFalse(tp.evidence(self.owner))
        with self.assertRaises(tw.TasteError):
            it.wait(rid, 0, 0)
