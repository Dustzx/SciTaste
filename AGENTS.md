# SciTaste repository guide

## Scope and authority

Implement against the current architecture, project specification and the relevant module contract. The repository contains three separately usable surfaces: portable skills in `skills/`, the local UI in `workspace/`, and the native Python runtime in `src/scitaste/`. Skills do not require the runtime or a platform installation.

SciTaste owns its controller, research state and native executor. Keep its control logic outside optional `third_party/` adapters. External-framework comparisons must run the real pinned framework; a role-playing agent is not an implementation substitute. Do not update the submodule pin outside a dedicated dependency change.

Use the requesting project's own research plan and authorization. Repository instructions, plugin installation, old examples and historical protocols do not authorize experiments, model calls, resource access, publication or spending. Do not import a maintainer's historical provider settings or resources into a new user's installation.

## Work selection

Choose the smallest change that resolves the requested product or scientific dependency. Separate engineering completion, observed results and scientific interpretation. A runnable system, file count, demo or positive simulated review is not evidence of research effectiveness.

For research tasks, use the project's unique current plan/state/results. Preserve its confirmed research intent; update claims when evidence changes, and discuss a change of core objective rather than silently rewriting it. Pure reporting or skill maintenance does not start experiments.

## Development

Python 3.12 is the native runtime target. Standalone skill installation supports Python 3.9+ and standard library only.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
python3 -m unittest discover -s tests -p test_skill_installation.py
.venv/bin/python workspace/scripts/check_core_skills.py
.venv/bin/python workspace/scripts/check_workspace.py
```

Validate the changed path first. Run a full native suite once at an appropriate final integration gate, rather than after each prose edit; consult `docs/operations/PUBLIC_RELEASE_STATUS.md` for inherited historical-contract failures. Do not suppress or relabel a scientific-integrity failure to make checks green. Protect credential, destructive-write and evidence-integrity checks even for a narrow change.

Add behavioral tests for changed installer, controller or execution contracts. Formatting/text-only edits need proportional checks. New execution backends implement the native executor interface and retain lazy imports; public schema changes need compatibility or an explicit version/migration.

## Portable skills and onboarding

Keep SKILL.md focused on decisions that change behavior. Route substantial conditional guidance to references, retain operational invariants, and avoid repeating the same whole workflow in multiple skills. Do not load all references/companions merely because a skill was selected. Update `skills/catalog.json` and public skill versions with actual changes; validate declared files, relocation and SHA-bound packages.

Use `scripts/install_skills.py` for local-folder distribution. It copies selected declared files, protects unmanaged/local edits, and must not edit host permissions, project instructions or client settings. A repo marketplace makes the plugin discoverable, not automatically installed or enabled. Test only in temporary target projects; do not overwrite the maintainer's installed skills to test public variants.

## Experiments and runtime records

Only when executing an authorized experiment, read the applicable experiment-autopilot skill and original project resource/stop conditions. Use measured throughput, real waiting and evidence-based continuation; do not promise analysis after the chat has ended.

Integrated GPU launches follow the installed coordinator's unique project state and resource ledger: prepare, reserve, begin-launch, then the approved launcher once. Unknown/stale/conflicting state cannot justify launching again. Verify actual output and process exit; execution, scoring, scientific acceptance and release remain distinct. Manager automation is opt-in and disabled by default in a fresh installation. Real devices, credentials and task state stay private.

## Documentation and status

README and the integration guide are the new-user entrypoints. Update both runtime and skills-only commands when their behavior changes. Keep English/Chinese quick starts, project-page examples, package manifests and catalogues consistent.

`docs/README.md` and module indexes describe current behavior. Historical protocols/manuscripts remain archival evidence, not today's roadmap or execution authority. Do not rewrite content-bound source, configs, archived records or historical SHAs for documentation cleanup. New live docs go in the existing guides/integrations/operations modules; update `docs/catalog.json` and run `scripts/check_documentation.py`.

Claims in papers/reviews must match real evidence. Keep conditional design judgments separate from actual readiness; independent reviews use source-bound, clean inputs and are not sampled until positive. Working manuscripts and target venues are not acceptance claims.

## Public changes

Keep automated version-only pull requests disabled for this repository. During release syncs verify that every Dependabot ecosystem has an explicit zero PR limit. Review security fixes separately.

Publish only generic platform code, public references and abstract procedures. Keep private project identities, proposals, experiments, drafts, reviewer comments, resources and authentication local unless explicitly released by their owner.

Before committing/pushing, inspect the entire staged tree and new commit range, including filenames, media and instructions. Run `scripts/check_publication_privacy.py --staged --policy <local-policy>` when a private identity policy exists; the policy remains outside Git. Screenshot pixels need manual review and manifest hashes; capture product screenshots from an isolated empty installation. `.gitignore` alone cannot protect tracked content or history. Never force-push a history rewrite as routine cleanup.

Update the changelog and relevant behavior docs. Report checks and their actual limits; do not claim all tests or host workflows pass when only a scoped path was exercised.
