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

## Native tests and public research fixtures

Before the history cleanup, 57 native tests failed on both main and the client branch. Resource definitions, inventories and the proposal had been redacted. Their historical digests still identified the original inputs. This also prevented several negative tests from reaching the intended permissions and approval checks.

The public tests now use temporary copies of metadata. `tests/fixtures/public_bindings_v1.json` pins both the input and output of each substitution. The standalone acquisition fixture has its own candidate and resource corpus. Review tests retain the archived corpus. The preflight fixture locates six corresponding commits in the cleaned history and still verifies ancestry and individual file digests. Fetch the full Git history and initialize submodules before running these tests.

These fixtures carry no authority to execute an experiment or validate a historical result. No production loader accepts a mismatched hash. An intentional fixture revision requires review of the public inputs, their transitive references and the expected digests. Never regenerate expected values inside a test or restore private inputs. Re-clone after the history cleanup and transfer local edits separately to avoid reconnecting old history.

CI checks the site, publication boundaries and clients separately. Main pushes, manual runs and changes outside the client and presentation allowlist still run the full native suite.

## Public hosting and repository metadata

The repository default branch is `main`. The GitHub Pages setting was not enabled at the initial check; the README therefore points to working repository docs instead of promising a deployed project page. `site/` is still locally previewable and its setup is documented in `site/README.md`.

The previously empty About description now describes portable research skills and the optional workspace; its homepage points to the repository quick start. Both values were saved and re-read using the owner's existing authorized GitHub session. No authentication settings or hosting configuration were changed.

See [onboarding](https://github.com/Dustzx/SciTaste/actions/workflows/onboarding.yml) and [native CI](https://github.com/Dustzx/SciTaste/actions/workflows/ci.yml) for the status of each revision.

## Reproduce the basic checks

```bash
python3 -m unittest discover -s tests -p test_skill_installation.py
python3.12 workspace/scripts/check_core_skills.py
python3.12 scripts/check_documentation.py
```

For the native workspace, create a Python 3.12 environment, install the workspace extra with `python -m pip install -e '.[workspace]'`, then run `python workspace/scripts/check_workspace.py`. Browser tests additionally need Playwright/Chromium; PDF editing needs its declared tools. No check above requires paid model inference, a real GPU or private project records.
