# Integrate with your AI coding assistant

Choose **skills only** for an existing assistant. Choose the **workspace** only if you also want the local dashboard and project metadata UI. Neither path starts scientific experiments. The skills follow the Agent Skills folder format; installer checks are separate from a host's ability to execute their workflows.

## Install selected skills

From a cloned SciTaste repository, with Python 3.9+ and no package dependencies:

```bash
python3 scripts/install_skills.py list
python3 scripts/install_skills.py install --tool codex \
  --project /path/to/your-project --preset writing
```

| Client | Installer option | Project scope | Personal scope | Invocation |
| --- | --- | --- | --- | --- |
| Codex | `--tool codex` | `.agents/skills/` | `~/.agents/skills/` | `/skills` picker or `$research-report` |
| Claude Code | `--tool claude` | `.claude/skills/` | `~/.claude/skills/` | `/research-report` |
| Cursor / compatible Agent Skills editor | `--tool cursor` | `.cursor/skills/` | `~/.cursor/skills/` | Agent skill picker; client UI varies |
| Other compatible host | `--tool generic --dest <directory>` | Explicit directory | Explicit directory | Follow that host's instructions |

Use exactly one scope: `--project <existing-project>`, `--user`, or `--dest <skills-directory>`. A project copy can be committed to your own repository for teammates. A user copy is local to that machine, not automatically available to cloud agents. Legacy Codex installations that use a different skill root can select it with `--dest`; don't install duplicate names into several roots unintentionally.

The installer copies only the selected catalogue files, including references, helpers and optional UI metadata. It never edits AGENTS.md, CLAUDE.md, MCP configuration, permissions or model settings; it doesn't install Python dependencies or run skill scripts. All examples are local file installation, not remote model calls.

### Select by task

- `--preset writing`: prose/figures, supplementary material, reporting.
- `--preset research`: paper/evidence iteration, reporting, evidence knowledge.
- `--preset runtime`: authorized experiment execution, GPU coordination, opt-in supervision.
- `--skill research-report research-writing-figures`: explicit subset.
- `--all`: all fourteen; no implication that every workflow is needed at once.

### Transfer a writing workflow to a collaborator

Keep the private manuscript in a separate project. From the SciTaste repository, run the following commands with an existing project directory.

```bash
python3 scripts/install_skills.py install --tool codex --project ../my-paper --all
python3 scripts/install_skills.py verify --tool codex --project ../my-paper --all
```

Open the project in Codex. Give the assistant the local SciTaste repository path and the source revision. Use `$research-paper-iteration` to reconcile claims with evidence. Use `$research-writing-figures` and `$research-taste-iteration` for new compositions. The assistant can use the [selection protocol](../../skills/research-taste-iteration/references/platform-loop.md) to create a deck and wait in its active thread. A finished or closed session cannot be restarted by a browser click.

Start the [workspace](../../README.md#quick-start) on loopback. In `/#/skills`, enter the same project ID and select the relevant stage. Only the private prompt includes matching personal rules. ZIP packages remain portable. Preference data lives under `workspace/private/` with the browser identity in local storage. Keep that directory and browser state private. Each collaborator starts with their own profile. Community posts are visible within the same local instance.

For figure import, use public arXiv, ACL Anthology, OpenReview, CVF or NeurIPS links. Check the extracted crop and attribution against the original. Linux needs `pdftotext`, `pdftoppm` and `prlimit`. The importer checks up to 32 pages and limits each PDF to 32 MiB.

For cloud editing, obtain project access through the collaborator’s account. Download the current source before editing, build locally, compare against a fresh download to merge concurrent changes, then update only agreed files. Rebuild and inspect the shared PDF. Neither installing skills nor preparing a task writes to the manuscript service.

### Confirm discovery and first use

1. Run `verify` with the same tool, scope and selection as `install`.
2. Open the target project in the client and inspect its skill picker. Codex detects local skill changes; if a client caches its list, restart it.
3. Explicitly invoke one skill with existing project inputs. For example:

```text
$research-report Read the existing project notes and results.
Produce a short source-bound progress brief. Do not start experiments.
```

In Claude Code use `/research-report` instead. Skills are authored in Chinese; specify another output language if needed. Script/browser/PDF/subagent requirements apply only when entering that part of a workflow. An installed folder is not proof that every optional tool is available.

## Update or remove

```bash
git pull --ff-only
python3 scripts/install_skills.py install --tool codex \
  --project /path/to/your-project --preset writing --update
```

Updates require the installer's `.scitaste-install.json` and matching hashes for the previous files. Unmanaged skills, local edits, extra files and unsafe symlinks are rejected. There is no force-overwrite switch. Merge your changes manually or choose another destination. A whole install request is checked for conflicts before any selected skill is replaced; replacement is atomic per skill, not a transaction across the entire set. Do not edit installed files concurrently with an update.

To remove a copy, verify it first, then delete only its installed skill directory after retaining any customization you need. Do not delete your whole skills root. The installer has no background updater and doesn't change your private SciTaste installation.

## Plugin option for supported Codex clients

The repository includes root `plugin.json`, a `.codex-plugin/plugin.json` compatibility fallback, and `.agents/plugins/marketplace.json`. They point at the same fourteen skills; there are no bundled MCP servers, hooks, credentials or automatic services.

For Codex clients supporting Git/local marketplaces:

```bash
codex plugin marketplace add Dustzx/SciTaste
```

Then open the client's Plugins directory, choose the **SciTaste Research Workflows** source and install **SciTaste**. Newer CLI versions may also expose plugin installation commands; use that client's `codex plugin --help`. Adding a marketplace makes a source discoverable; it is not itself installation or enabling. Avoid simultaneously installing the plugin and direct folders with the same skill names.

This is a repo/local marketplace package, not a claim of universal-directory listing or organizational approval. Availability varies by client/version. If unsupported, use the direct folder installer. Nothing is registered into the maintainer's own client during repository validation.

## Optional platform

Python 3.12 with `python -m pip install -e '.[workspace]'` runs the workspace, including NumPy required by native metadata views. See the [workspace quick start](../../workspace/README.md). Use optional extras only for actual workload needs. The skills package does not require this runtime or the maintainer's resources.

For an assistant without skill discovery, point it at the chosen SKILL.md in a local clone and ask it to read the linked references as needed. The workspace can also prepare a compact task Markdown plus a complete reference ZIP. Markdown alone requires the clone/ZIP to resolve supporting files.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Skill missing | Installed scope matches the project opened in the client; no managed policy disables local skills; refresh/restart the client |
| Duplicate entries | Same name installed in user/project/plugin/legacy roots; keep the intended copy |
| Existing-skill error | Installer protects unmanaged or locally modified content; inspect/merge instead of overwriting |
| Optional tool absent | Stay within the achievable subtask; install/configure that tool separately before claiming its result |
| Runtime import error | Use the Python 3.12 venv, not the skills-only Python interpreter |
| No projects/resources shown | Fresh installs are empty; configure your own [local records](../../workspace/docs/PUBLIC_WORKSPACE.md) |

## Sources and validation boundary

Checked 2026-12-02 against [official Codex skills](https://developers.openai.com/codex/skills/), [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins), [Claude Code skills](https://code.claude.com/docs/en/skills), and [Cursor's skill documentation](https://cursor.com/docs/context/skills). Host locations and client behavior can change; no automatic support for all versions/cloud surfaces is promised. See [current public validation](../operations/PUBLIC_RELEASE_STATUS.md) for what was actually tested, rather than inferred from file installation.
