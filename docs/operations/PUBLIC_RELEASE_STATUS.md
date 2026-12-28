# Public release status

## Client preview · 2026-12-29

[Installation and downloads](../../clients/README.md) cover Linux, the local browser workbench, Windows x64 0.3.0 and Android Open 0.4.1. Windows supports independent local conversations and synchronized Linux history. The public workspace includes the desktop entry and a local-only chat service. Browser and GTK tests use temporary profiles and simulated replies. Windows binaries are unsigned. A cross-build and an isolated SSH transport test do not verify Windows console prompts or installation. Android uses a preview signature and a separate QR pairing protocol. Device and external-network tests remain open.

## Earlier workspace checks

Distribution checked 2026-12-20. This page describes the public distribution, not private project progress or a new scientific result. Historical contracts/manuscripts remain separately version-bound.

| Surface | Available | Boundary |
| --- | --- | --- |
| Standalone skills | Fourteen portable entrypoints, conditional references and helpers; subset installer and guarded updates | No platform/runtime/model is required to install; optional workflow tools must exist before use |
| Codex discovery | Actual local Codex app-server discovered fourteen enabled skills in an isolated target project | Discovery only, no model turn or scientific task execution; other client versions can differ |
| Claude Code / Cursor | Documented folder conventions and temporary-directory installation checks | No claim of end-to-end execution in those clients |
| Plugin package | Portable manifest, Codex fallback and repository marketplace | Local/Git source, not universal-directory publication; install availability depends on client |
| Local platform | Skill handoffs, literature/venue snapshots, native metadata, figures and optional project records | Fresh installs have no maintainer projects, credentials or resources; live execution is opt-in |
| Drawing references | Five separately reviewed author-authorized previews | Composition references, not platform experimental results; see reference-use notice |
| Native research runtime | Offline controller and historical research contracts | Engineering implementation is not measured headline effectiveness |

## Verified distribution checks

- Standard-library installer tests use temporary projects for the three host roots, a custom root, all fourteen skills, conflict handling, local-edit protection, source hashes and managed updates.
- Portable handoff checks exercise all fourteen skills, compact prompts, complete ZIPs, relocation, stale-revision rejection and package hashes.
- Codex CLI `0.177.1` was queried through `initialize` and `skills/list` after isolated project installation; all fourteen were found enabled. No client configuration or personal skill files were changed.
- A fresh Python 3.12 venv with `pip install -e '.[workspace]'` passed all 24 workspace checks; the offline demo was checked in the previous release. NumPy is required by imported native metadata types, so base-package installation alone is insufficient for those views.
- Workspace checks use empty report/resource directories and synthetic local metadata, with no model or GPU calls. Screenshots come from that isolated installation.
- Documentation links/inventory, formatting/lint and selected-tree publication boundaries are checked separately. Their success is not a full test-suite or research-effectiveness claim.

The 2026-12-20 checks also covered a managed upgrade from 11 to 14 skills, 123 packaging checks, 25 local interaction, profile and community tests, desktop/mobile navigation and a browser choice returned to a waiting thread. No private profiles or credentials are bundled.

The integration guide explains the minimum dependencies and verification steps for each path. The independent **Assistant onboarding** CI workflow checks no-network skill installation on Python 3.9/3.12, packaging on 3.12, and the lightweight workspace in a separate job. Its result does not replace the native **CI** workflow.

## Known native-suite limitation

The [main run](https://github.com/Dustzx/SciTaste/actions/runs/50614762325) and [client preview run](https://github.com/Dustzx/SciTaste/actions/runs/52383650288) failed the same 57 test cases, with 2,076 passes and 25 skips each. The logs include 33 compute resource digest errors, eight program inventory binding errors and seven frozen model-role inventory errors. These results concern the native research suite. Python setup, the portable installer and fresh workspace checks succeeded.

CI checks code quality, publication boundaries, the site and the clients separately. A pull request limited to clients, the static site, workspace web assets or the listed top-level documentation uses those checks and onboarding. Main pushes, manual runs, CI changes and any unclassified paths still require the full native research suite. A skipped suite gives no evidence of native readiness. Inspect the job summary and the retained JUnit report for failed runs.

On 2026-12-20 a native suite run during integration recorded 2,028 passes, 22 skips and 108 failures. Of these, 107 also failed on unchanged `d0311c0` in the same environment. The installer test had loaded the old count before the catalogue change. Its fourteen-skill check passed on rerun. Two homepage tests now check the current public title, mascot and catalogue size and passed on rerun. The other 105 failures include an uninitialized external submodule and historical hash checks. The later hosted runs above provide a separate baseline.

The prior full-suite attempt reached 800 passing and 19 skipped tests before being stopped to diagnose 23 failures. The same 23 selected tests failed on unchanged public baseline `18179ac`; they include frozen content/hash contracts affected by historical public-source redaction. The remaining full suite was not certified by that attempt.

This onboarding update does not rewrite historical source/data/model identities, regenerate old scientific receipts, or suppress the native tests. `make check` remains available and may fail. Keep that status visible rather than interpreting a successful skill installation as a clean native research suite.

## Public hosting and repository metadata

The repository default branch is `main`. The GitHub Pages setting was not enabled at the initial check; the README therefore points to working repository docs instead of promising a deployed project page. `site/` is still locally previewable and its setup is documented in `site/README.md`.

The previously empty About description now describes portable research skills and the optional workspace; its homepage points to the repository quick start. Both values were saved and re-read using the owner's existing authorized GitHub session. No authentication settings or hosting configuration were changed.

The unauthenticated Actions API was rate-limited. An authenticated browser recheck confirmed that [native CI for `925ca8b`](https://github.com/Dustzx/SciTaste/actions/runs/46788807948) failed, consistent with the need to keep the full native-suite limitation visible. Results for newer commits must be checked in [Assistant onboarding](https://github.com/Dustzx/SciTaste/actions/workflows/onboarding.yml) and [native CI](https://github.com/Dustzx/SciTaste/actions/workflows/ci.yml); local success is not a remote-CI result.

## Reproduce the basic checks

```bash
python3 -m unittest discover -s tests -p test_skill_installation.py
python3.12 workspace/scripts/check_core_skills.py
python3.12 scripts/check_documentation.py
```

For the native workspace, create a Python 3.12 environment, install the workspace extra with `python -m pip install -e '.[workspace]'`, then run `python workspace/scripts/check_workspace.py`. Browser tests additionally need Playwright/Chromium; PDF editing needs its declared tools. No check above requires paid model inference, a real GPU or private project records.
