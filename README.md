<h1 align="center"><img src="site/assets/scitaste-mascot-cropped.png" width="84" align="absmiddle" alt="SciTaste researcher holding hot coffee and a SciTaste notebook."> &nbsp; SciTaste</h1>
<p align="center"><strong>Your research taste, throughout automated research.</strong></p>
<p align="center"><a href="https://github.com/Dustzx/SciTaste/releases/tag/clients-0.5.1">Desktop downloads</a> · <a href="#scitaste-mobile-in-action">Mobile tour</a> · <a href="https://github.com/Dustzx/SciTaste/releases/tag/clients-0.5.1">Open downloads</a> · <a href="#quick-start">Quick start</a> · <a href="docs/integrations/AI_ASSISTANTS.md">Codex & other assistants</a> · <a href="README.zh-CN.md">中文说明</a> · <a href="docs/operations/PUBLIC_RELEASE_STATUS.md">Current status</a> · <a href="docs/README.md">Documentation</a></p>

You decide which questions matter and what counts as convincing evidence. SciTaste uses those judgments to guide your AI assistant as your research evolves.

Start with portable **skills** in your AI coding assistant; add the optional **local workspace** or **native runtime** as needed. Skill installation requires only Git and Python 3.9+.

## SciTaste Mobile in action

**[Open 0.5.1 Research Desk](clients/mobile/README.md#科研工作台)** connects Android, iOS development builds and desktop browsers to Tavi chat and tasks, role-based discussions, prompt skills, provider and Codex account selection, and the Research Island feed. Tavi supports foreground reminders and optional browser notifications. Mobile background push and the map are still pending. Open **SciTaste 科研台** from the Windows Start menu or run `bash clients/research-desk.sh` in the Linux bundle. Requires Python 3.10+ and OpenSSL.

Before a lab meeting, ask Tavi which results still need checking, review a figure in a group chat and save reusable review steps as a skill.

These **SciTaste Mobile** Android emulator screenshots use sample conversations, posts, accounts and quotas. AI platform settings come from a preview build. The separate [Open 0.5.1](https://github.com/Dustzx/SciTaste/releases/tag/clients-0.5.1) client has a different feature set. Select any image to enlarge it.

<table>
<tr>
<th width="33%">Tavi assistant</th>
<th width="33%">Group chat</th>
<th width="33%">Skill management</th>
</tr>
<tr>
<td><a href="site/assets/platform-native-tavi.png"><img src="site/assets/platform-native-tavi.png" alt="Tavi assistant · Ask what changed and turn open tasks into meeting notes." width="280"></a></td>
<td><a href="site/assets/platform-native-team.png"><img src="site/assets/platform-native-team.png" alt="Group chat · Bring lab, writing and figure assistants together to review one plot." width="280"></a></td>
<td><a href="site/assets/platform-native-skill.png"><img src="site/assets/platform-native-skill.png" alt="Skill management · Enable skills, build plans or set group rules." width="280"></a></td>
</tr>
<tr>
<td valign="top">Ask what changed and turn open tasks into meeting notes.</td>
<td valign="top">Bring lab, writing and figure assistants together to review one plot.</td>
<td valign="top">Enable skills, build plans or set group rules.</td>
</tr>
<tr>
<th width="33%">Community</th>
<th width="33%">AI platforms · Preview</th>
<th width="33%">Codex accounts</th>
</tr>
<tr>
<td><a href="site/assets/platform-native-community.png"><img src="site/assets/platform-native-community.png" alt="Community · Browse topics and save study notes." width="280"></a></td>
<td><a href="site/assets/platform-native-ai.png"><img src="site/assets/platform-native-ai.png" alt="AI platforms · Preview · Check Codex and Qwen Code and set model defaults." width="280"></a></td>
<td><a href="site/assets/platform-native-account.png"><img src="site/assets/platform-native-account.png" alt="Codex accounts · Pick an account and set when to switch." width="280"></a></td>
</tr>
<tr>
<td valign="top">Browse topics and save study notes.</td>
<td valign="top">Check Codex and Qwen Code and set model defaults.</td>
<td valign="top">Pick an account and set when to switch.</td>
</tr>
</table>

<details>
<summary>More screenshots · Tavi preferences, quota overview and Research Island</summary>

<table>
<tr>
<th width="33%">Tavi preferences</th>
<th width="33%">Quota overview</th>
<th width="33%">Research Island</th>
</tr>
<tr>
<td><a href="site/assets/platform-native-assistant.png"><img src="site/assets/platform-native-assistant.png" alt="Tavi preferences · Choose what Tavi can monitor and manage research preferences." width="280"></a></td>
<td><a href="site/assets/platform-native-balance.png"><img src="site/assets/platform-native-balance.png" alt="Quota overview · Swipe the home card to compare five-hour and weekly allowances." width="280"></a></td>
<td><a href="site/assets/platform-native-island.png"><img src="site/assets/platform-native-island.png" alt="Research Island · Visit landmarks, talk to characters and pick up quests." width="280"></a></td>
</tr>
<tr>
<td valign="top">Choose what Tavi can monitor and manage research preferences.</td>
<td valign="top">Swipe the home card to compare five-hour and weekly allowances.</td>
<td valign="top">Visit landmarks, talk to characters and pick up quests.</td>
</tr>
</table>

</details>

## Try the client beta

[Windows x64 installer](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Setup-0.5.1-x64.exe) · [Linux package](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Linux-0.5.1.tar.gz) · [Android Open 0.5.1 APK](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Open-0.5.1.apk) + [station launcher](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Station.pyz)

[iPhone and iPad project](ios/README.md) · [Safari via trusted HTTPS](clients/mobile/README.md#手机上使用). The native preview requires your own signing team.

Windows builds are unsigned. Check the [Open 0.5.1 checksums](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SHA256SUMS) or [desktop checksums](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SHA256SUMS) before installing. Android requires a trusted computer running the station launcher.

[Download the source ZIP](https://github.com/Dustzx/SciTaste/archive/refs/heads/main.zip) · [中文上手指南](README.zh-CN.md#快速体验客户端) · [Connect a workstation](workspace/README.md#service-hub-preview)

Extract the ZIP and open a terminal in the folder containing `start.py`. With Python 3.12, run `py -3.12 start.py` on Windows or `python3 start.py` on Linux or macOS. A local echo chat opens in your browser. Send a line to check the interface. No account, model, GPU or package install is needed. Press Ctrl+C to stop.

Add `--check` for a local tool inventory. With an existing signed-in Codex CLI, use `--codex` and paste the private code shown in the terminal into the local page. That starts a separate chat in a temporary folder. Sending a message can use your provider quota. Keep the code private.

Linux bundles also include the hub and station. For a private beta, sign in at the address supplied by the host. For a separate local account store run `python3 start.py --hub`. Use the first Linux command in the station dialog for chat. Remote browsers need a trusted workbench tunnel. Native mobile apps use their own QR pairing.

**[Try the service hub from source](workspace/README.md#service-hub-preview)** · Explore the community, download skills and register devices. This beta keeps model credentials and conversations on each user's own workstation.

Use matching 0.5.1 Android, iOS and station builds to [sync recent text](clients/mobile/README.md#浏览器跨端续聊) with a desktop browser. Run `python3 clients/mobile/server.py --pair --history personal` after installing the mobile requirements. Omit `--history personal` for memory-only storage. The separate desktop workbench keeps its own history.

**[Client setup](clients/README.md)** · Get Windows x64 0.5.1 and Linux desktop sources from the [preview release](https://github.com/Dustzx/SciTaste/releases/tag/clients-0.5.1). On desktop, run Windows independently or link it to Linux for live conversation history. On mobile, pair Android by QR code or use the mobile browser.

## Quick start

### 1. Use skills in your existing assistant

Requires Git and Python 3.9+. Clone once, then install only what you need:

```bash
git clone https://github.com/Dustzx/SciTaste.git
cd SciTaste
python3 scripts/install_skills.py install --tool codex \
  --project /path/to/your-project --preset writing
```

In **Codex**, open your target project, use `/skills` to find a skill, or ask:

```text
$research-writing-figures Improve this paper's introduction and teaser.
Use the existing manuscript and reference figures; do not start experiments.
```

The `writing` preset contains writing/figures, supplementary-material editing, and research reporting. It copies complete skill folders into your project's `.agents/skills/`. No host settings, project instructions, or services are changed. Existing or customized skills are protected. If discovery has not refreshed, restart the client. See the [official Codex skill guide](https://developers.openai.com/codex/skills/).

For **Claude Code**, use `--tool claude` instead, then invoke `/research-writing-figures`. For **Cursor**, use `--tool cursor` and select the installed skill in Agent. Other Agent Skills hosts can use `--dest /path/to/their/skills`. These paths follow the hosts' documented skill conventions; client permissions and available tools still apply. See the [integration guide](docs/integrations/AI_ASSISTANTS.md) for project/user scope, updates, plugin installation, and troubleshooting.

```bash
# Inspect all skills and presets
python3 scripts/install_skills.py list

# Verify the installed writing preset without executing a workflow
python3 scripts/install_skills.py verify --tool codex \
  --project /path/to/your-project --preset writing
```

Prefer a plugin? This repo includes a portable `plugin.json`, a Codex compatibility manifest, and a repo marketplace. In clients supporting local/Git marketplaces, add `Dustzx/SciTaste`, then select **SciTaste** in the Plugins directory. Marketplace availability varies by client; direct skill installation above is the simpler fallback. This package is not claimed to be listed in the universal plugin directory.

### 2. Run the optional research workspace

Requires Python 3.12. Install the workspace runtime (including NumPy for native metadata views), without model, full-study, or GPU dependencies:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -e '.[workspace]'
.venv/bin/python workspace/scripts/serve_web.py --host 127.0.0.1 --port 8765
```

Open [My desktop](http://127.0.0.1:8765/#/desktop). Choose 工作台 for paired chat after installing the [local workbench service](clients/README.md).

![SciTaste desktop](site/assets/platform-desktop.png)

Open **<http://127.0.0.1:8765>**. Use Linux or WSL for the complete workspace. PDF figure extraction uses Poppler and `prlimit` (Debian/Ubuntu packages `poppler-utils` and `util-linux`). The server runs in the foreground; stop it with Ctrl+C. Refreshing pages and preparing skill tasks do not call a model or launch experiments.

| Page | Purpose |
| --- | --- |
| `/#/desktop` | Pin tools or combine them into personal workspaces |
| `/#/my-taste` | Review, scope and withdraw preferences across seven dimensions |
| `/#/inspiration` | Import supported public papers, compare figures and return choices to a waiting session |
| `/#/taste-iteration` | Compare candidates and prepare the next iteration |
| `/#/community` | Explore a local community, try fictional examples and choose what to share on this instance |
| `/#/skills` | Browse fourteen skills; prepare a compact task or download its full reference ZIP |
| `/#/figure-assets?view=references` | Five author-authorized composition references, with source/content boundaries |
| `/#/program` | Browse the bundled venue snapshot; verify dates at the official venue before use |
| `/#/progress` | Read your connected project evidence; empty until local records are configured |
| `/studio/` | Native project metadata and research workspace |

The public clone includes literature/benchmark snapshots, not the maintainer's experiments. Projects, resources, credentials, reports and shared experience start empty. The [workspace guide](workspace/README.md) explains how to connect your records. The [authenticated gateway](workspace/docs/REMOTE_ACCESS.md) is optional and requires separate setup; it is not enabled by the quick start.

<p align="center"><img src="site/assets/platform-skills.png" width="1000" alt="Public SciTaste skill directory, captured from an isolated installation with no private projects."></p>

### 3. Explore the native runtime

With the optional package installed:

```bash
.venv/bin/scitaste run demo --output outputs/demo --seed 7
```

This runs a deterministic offline controller example. Inspect the generated state and decisions; a demo is not a scientific effectiveness result. CLI output defaults to `outputs/`; workspace projects use `workspace/outputs/`. Live model backends, research executors and external adapters are opt-in; API, resource and data authority must come from your own project. AutoResearchClaw is optional, not a quick-start prerequisite.

## Available skills

| Workflow | Skill |
| --- | --- |
| Paper prose, teaser, method figures | [research-writing-figures](skills/research-writing-figures/SKILL.md) |
| Frozen-manuscript supplementary material | [research-supplement](skills/research-supplement/SKILL.md) |
| Research briefs and progress | [research-report](skills/research-report/SKILL.md) |
| Claim, manuscript, review and evidence iteration | [research-paper-iteration](skills/research-paper-iteration/SKILL.md) |
| Authorized execution, measured waiting and continuation | [experiment-autopilot](skills/experiment-autopilot/SKILL.md) |
| Shared GPU admission and release | [gpu-resource-coordination](skills/gpu-resource-coordination/SKILL.md) |
| Explicitly enabled runtime supervision | [research-progress-supervision](skills/research-progress-supervision/SKILL.md) |
| Reviewer issues, evidence and rebuttal | [research-rebuttal](skills/research-rebuttal/SKILL.md) |
| Evidence indexing and duplicate-work coordination | [research-knowledge](skills/research-knowledge/SKILL.md) |
| Versioned multi-window handoffs | [project-collaboration](skills/project-collaboration/SKILL.md) |
| Reuse of already-authorized local browser access | [browser-session-reuse](skills/browser-session-reuse/SKILL.md) |

Skills are currently written in Chinese; you can request English output. Each has a short entrypoint and conditional references. They remain portable without SciTaste-specific tools; optional platform actions require the corresponding local setup. They do not grant experiment, account, resource, publication or spending authority. Install presets or individual skills rather than loading every workflow for every task.

## Project status

The [public status record](docs/operations/PUBLIC_RELEASE_STATUS.md) separates available features, checked paths, historical research contracts, and open gaps. Skills and local workspace integration are independently checked. The full native research test suite is **not currently clean**: frozen historical contract/hash tests fail in the existing public baseline. Do not interpret the focused onboarding checks as a full-suite pass or research validation.

The repository also contains a historical working manuscript and version-bound research protocols. Their dates and target venues are archival context, not a current submission commitment. No private project state or results are required for the installation paths above.

## Development and documentation

```bash
.venv/bin/python -m pip install -e '.[dev]'
python3 -m unittest discover -s tests -p test_skill_installation.py
.venv/bin/python workspace/scripts/check_core_skills.py
.venv/bin/python workspace/scripts/check_workspace.py
```

The full historical suite is available through `make check`; see the current status and [contributor guide](CONTRIBUTING.md) before interpreting its failures. Study, browser, PDF and GPU extras are needed only for their respective workflows.

- [AI assistant integration](docs/integrations/AI_ASSISTANTS.md) · [中文接入](README.zh-CN.md)
- [Architecture](docs/ARCHITECTURE.md) · [Roadmap](docs/ROADMAP.md) · [Full workflow reference](docs/FULL_WORKFLOW.md)
- [Documentation home](docs/README.md) · [Public workspace contract](workspace/docs/PUBLIC_WORKSPACE.md)
- [Research concept](docs/INNOVATION_MAP.md) · [Portable skill API](workspace/docs/CORE_SKILLS.md)

Source code and generic procedures are [MIT licensed](LICENSE). Drawing previews have a separate [reference-use notice](workspace/web/assets/figure-references/NOTICE.md); third-party components retain their own rights.
