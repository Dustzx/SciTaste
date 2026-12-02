<p align="center">
  <img src="site/assets/scitaste-mark.svg" width="96" alt="SciTaste">
</p>

<h1 align="center">SciTaste</h1>

<p align="center"><strong>SciTaste: Learning Scientific Taste for Autonomous Research Decision Making</strong></p>

<p align="center">
  An independent, evidence-native system for deciding what an autonomous researcher should do next.
</p>

<p align="center">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3d3a34">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-a65d2e"></a>
  <img alt="Status: research preview" src="https://img.shields.io/badge/Status-research_preview-68715e">
</p>

<p align="center">
  <a href="https://dustzx.github.io/SciTaste/">Project page</a> ·
  <a href="#research-platform">Research platform</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="docs/INNOVATION_MAP.md">Innovations</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture</a> ·
  <a href="docs/ROADMAP.md">Roadmap</a>
</p>

<p align="center">
  <a href="#research-platform"><img src="site/assets/platform-overview.png" width="1100" alt="SciTaste research platform: navigation for project progress, shared experience, core skills, branch comparison, literature, experiments, and submission planning."></a>
</p>

<p align="center"><sub>The local research platform, captured from the public repository with no private project records.</sub></p>

Generating more ideas, experiments, and prose is not enough. Autonomous research
also needs judgment: **which action is scientifically worthwhile now, why, what
could falsify it, and when to revise, pivot, or stop**.

SciTaste makes that judgment an explicit part of the research system. It owns the
controller, project state, native executor, evidence loop, paper/review loop, and
local interface. It runs without AutoResearchClaw; the unchanged upstream project
is available only as an optional compatibility adapter and external baseline.

> **Research preview.** The offline system and idea-to-paper control plane are
> implemented. Formal matched-system experiments and independent expert review
> are still pending, so no current result establishes SciTaste's headline
> effectiveness claim.

## Research platform

SciTaste includes a **local web platform for organizing research and deciding what
to do next**. Browse literature and benchmarks, inspect project evidence, compare
research branches, prepare reports, and connect each project to a submission plan.
The platform brings the five research stages and shared experience into one place;
the current development focus is Idea Research & Discovery.

| Workspace | What it provides |
|---|---|
| **Discovery** | Benchmark and method browsing, literature-reported scores, search, and shortlists. Literature scores are kept distinct from local measurements. |
| **Project progress** | Source-bound project briefs, motivation, related-work distinctions, method explanations, and evidence summaries when local project records are connected. |
| **Branch comparison** | Compare recorded branches, blockers, evidence, and publication routes alongside the shared experience pool. |
| **Submission planning** | A/B conferences from a pinned CCF-DDL snapshot and A/B journals from a CCF directory mirror, with filters, favorites, and timezone-aware conference deadlines. Unknown journal dates remain unknown. |
| **Native research desktop** | Create project metadata and inspect project lineage, plans, runs, papers, and evidence at `/studio/`. |
| **Core skills and handoff** | Download reusable procedures and templates, or prepare a project task with the complete skill and its version/SHA for an executing assistant. |

<table>
  <tr>
    <td width="50%"><a href="site/assets/platform-skills.png"><img src="site/assets/platform-skills.png" alt="Core skills page with research-report and research-paper-iteration procedures and task preparation."></a></td>
    <td width="50%"><a href="site/assets/platform-program.png"><img src="site/assets/platform-program.png" alt="Submission planning page with CCF A/B conferences and journals, area and rank filters, and deadline information."></a></td>
  </tr>
  <tr>
    <td align="center">Reusable core skills and task preparation</td>
    <td align="center">CCF A/B conference and journal planning</td>
  </tr>
</table>

Two [repository-owned core skills](workspace/docs/CORE_SKILLS.md) are available at
`/#/skills`:

- **[research-report](skills/research-report/SKILL.md)** — explain the motivation,
  novelty, concrete differences from nearby work, implementation, and measured
  evidence; organize visual material for reports and presentations.
- **[research-paper-iteration](skills/research-paper-iteration/SKILL.md)** — develop
  a complete intended manuscript, obtain independent venue-style reviews, run
  claim-critical experiments within authorization, and revise against actual
  evidence before finalizing the paper.

The **shared experience pool** stores project lessons, decisions, outcomes, and
their applicability; **core skills** encode reusable working procedures. Preparing
a skill task does not call a model, launch an experiment, or execute the procedure.

**What a fresh clone includes.** The public platform, literature/benchmark snapshots,
submission directory, native desktop, and both skills are reusable. Project progress,
branch results, and shared experience start empty. Connect your own records with
`SCITASTE_REPORT_ROOT` and the optional project-source settings in the
[workspace guide](workspace/README.md) and [data contract](workspace/docs/PUBLIC_WORKSPACE.md).
Project identities are read from your locally configured profiles; the public
repository contains no preloaded private project list. Public report exports contain configured narratives and summaries;
the author's local screenshot/PPT image-pack pipeline is not included in this release.

The screenshots above show the public version. Start it locally using the
[quick start](#quick-start); the [project page](https://dustzx.github.io/SciTaste/)
is a presentation site, while the research platform runs on your machine.

## Current focus: Idea Research & Discovery

**Learning Scientific Taste for Efficient Research Idea Discovery** is the current
implementation focus. Rapid Retrieval → Evidence Synthesis → Idea Construction →
Taste-guided Refinement brings the early FastResearch retrieval approach into
SciTaste's existing research system. FastResearch remains a historical directory
and compatibility identifier, rather than a second product brand.

The five stages are **Idea, Experiment, Writing, Figure, and Review**, joined by
Shared Scientific Taste. The long-term scope remains unchanged. The research
questions concern learning Taste, using it in decisions, transferring it across
stages, and measuring its effectiveness under finite budgets. Retrieval and a
working interface alone do not establish those claims.

## Why scientific taste?

High-quality papers, reviews, revisions, and outcomes contain decision experience,
not just passages to retrieve. SciTaste abstracts that experience into verified
**Taste Cases**, then judges candidate actions in the context of current evidence,
uncertainty, scientific value, and budget.

<p align="center">
  <a href="manuscripts/scitaste/assets/fig1-scitaste-control.svg">
    <img src="site/assets/scientific-taste-loop.svg" width="1000" alt="SciTaste forms verified Taste Cases from high-quality research, uses them to rank the next research action, and admits only evidence-bound results into project state.">
  </a>
</p>

<p align="center"><sub>Figure 1 of the working paper. Select the figure to inspect it at full size.</sub></p>

Retrieval helps locate relevant material; it is a transport layer, not the whole
mechanism. The core problem is learning **why a decision was good in context** and
whether that precedent should transfer to the present project. Failed and negative
outcomes remain visible instead of being rewritten as success.

## What SciTaste adds

| | Capability | Role |
|---|---|---|
| 01 | **Scientific Taste** | Ranks explicit research actions using evidence, precedent, uncertainty, value, and cost. |
| 02 | **Generation as Content** | Generates bounded project views around the current question instead of forcing every task into one dashboard. |
| 03 | **Tool Intelligence** | Uses typed model nodes at semantic decision points while deterministic gates retain execution authority. |

Together these support a nonlinear research loop:

```text
Discover ──► Evidence ──► Communicate ──► Review
    ▲            │              ▲            │
    └──── reformulate / pivot ◄──┴────────────┘
```

## What works today

- A first-party controller and revisioned `ResearchState` select and explain the
  next action.
- Discovery, evidence, writing, figures, review obligations, and backward routing
  share one project lineage.
- The native executor records content-bound runs, budgets, receipts, and evidence;
  optional CPU, local-GPU, API, and external-framework paths fail closed.
- Paper builds produce Markdown, TeX, PDF, assessments, and claim-linked artifacts.
- The local Generation-as-Content workspace provides project homes, conversations,
  immutable turns, generated surfaces, feedback-edited plans, and configuration controls.
- Every run, paper, review, evaluation, and interface surface belongs beneath one
  `outputs/projects/<project-id>/` tree.
- Shared resources remain in a secret-free registry; each project receives a versioned
  binding and can apply priority plans without exposing credentials or launching work.

See the [architecture](docs/ARCHITECTURE.md) for component boundaries and the
[innovation map](docs/INNOVATION_MAP.md) for the full research argument.

## Quick start

Python 3.12 is required so development, CI, and runtime preparation share one
language environment. The default path is offline and needs no API key, model
download, GPU, or external research framework.

```bash
git clone https://github.com/Dustzx/SciTaste.git
cd SciTaste
python3.12 -m venv .venv
.venv/bin/pip install -c requirements/python312-dev-study.lock -e '.[dev,study]'
.venv/bin/python workspace/scripts/serve_web.py --host 127.0.0.1 --port 8765
```

Open **<http://127.0.0.1:8765>** for the research platform. Use `/#/skills` for core
skills, `/#/program` for submission planning, and `/studio/` for the native desktop.
Default browsing and project metadata operations do not call model APIs or launch
GPU jobs. See the [workspace guide](workspace/README.md) for local record integration
and an optional persistent service.

For access from another machine on a private network or VPN, install the optional
[authenticated HTTPS gateway](workspace/docs/REMOTE_ACCESS.md). It keeps the app
on loopback, requires a generated login for pages and APIs, and stores all real
addresses, passwords and TLS material only in the installation’s private directory.

To inspect the offline controller separately, run the CLI demo:

```bash
.venv/bin/scitaste run demo --output outputs/demo --seed 7
```

Inspect `outputs/demo/research_state.json`, `decisions.jsonl`, and
`demo_summary.json` to see the selected actions and transitions. The CLI's default
`outputs/` and the integrated platform's `workspace/outputs/` are separate roots.
Create projects through the platform to keep them in its output tree.

Alternatively, create a CLI project and open its native interface on port 8766:

```bash
.venv/bin/scitaste project init \
  --project-id my-project \
  --title "My research project" \
  --research-direction "A falsifiable research direction"

.venv/bin/scitaste ui serve --outputs-root outputs --port 8766
```

Open <http://127.0.0.1:8766>. Loopback access establishes its protected browser
session automatically; the main page has no credential field.

For the complete offline Discovery → Evidence → Communication → Figure path, use
the [full-workflow guide](docs/FULL_WORKFLOW.md). The constraints file defines the
Linux Python 3.12 development/study environment; GPU workloads keep immutable
profiles because CUDA and model dependencies are measured resources.

## Research status

| Area | Current boundary |
|---|---|
| System | Core offline paths are implemented and tested; engineering correctness is not a scientific effectiveness result. |
| Evaluation | The resource-independent ICLR program is scientifically coherent. Its exact source/method proposal bundle is ready for owner review, while downloads, adapters, model choice, power, human review, and formal runs remain gated. |
| Paper | The tracked ICLR 2027 manuscript is a working research draft, not a publication-ready or accepted paper. |
| Review | Typed model and reviewer-obligation loops exist; independent expert review of the current manuscript remains incomplete. |

The manuscript source is
[`manuscripts/scitaste/main.md`](manuscripts/scitaste/main.md). Before interpreting
any pilot, read the [ICLR 2027 evaluation plan](docs/ICLR_2027_EVALUATION_PLAN.md)
and [core experiment strategy](docs/ICLR_2027_EXPERIMENT_STRATEGY_V1.md), then
inspect the
[machine-checkable evidence program](configs/evaluation/programs/iclr2027_scitaste_evidence_program_v1.yaml)
and its [no-run review package](configs/evaluation/programs/iclr2027_evidence_review_package_v1.yaml),
and [experiment decision dossier](docs/EXPERIMENT_DECISION_DOSSIER.md).

## Models and integrations

Live backends are opt-in and require an explicit caller gate. SciTaste supports
OpenAI-compatible APIs, an optional local Transformers backend, content-bound GPU
profiles, and declared external-system adapters. Secrets are read from environment
variables and are not stored in source, YAML, or output receipts.

## Documentation

Start with the [documentation home](docs/README.md) for current guides, source-bound contracts and historical records.

| Start here | Then go deeper |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | [Scientific Taste and the innovation map](docs/INNOVATION_MAP.md) |
| [Research platform](workspace/README.md) | [Portable core skills](workspace/docs/CORE_SKILLS.md) |
| [Full workflow](docs/FULL_WORKFLOW.md) | [Generation as Content](docs/guides/GENERATIVE_UI.md) |
| [Output layout](docs/guides/OUTPUT_LAYOUT.md) | [Native execution](docs/NATIVE_EXECUTION.md) |
| [Roadmap](docs/ROADMAP.md) | [Evaluation prelaunch gates](docs/EVALUATION_PRELAUNCH.md) |
| [Taste corpus curation](docs/TASTE_CORPUS_CURATION.md) | [Matched/placebo qualification](docs/taste/TASTE_CORPUS_PAIRING.md) |
| [Shared compute and model assets](docs/operations/COMPUTE_RESOURCES.md) | [ICLR 2027 experiment strategy](docs/ICLR_2027_EXPERIMENT_STRATEGY_V1.md) |

## Development

```bash
make install
make check
```

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. SciTaste is
released under the [MIT License](LICENSE).

### Portable skills and figure references

The workspace ships eleven focused [core skills](workspace/docs/CORE_SKILLS.md). Task handoffs load only the selected entrypoint; complete supporting references and scripts remain in version-bound ZIPs for use as needed. The public variants are maintained separately from private installations.

The [figure library](workspace/docs/FIGURE_ASSETS.md) includes five author-authorized diagram previews for composition reference and an initially empty local icon registry. These previews are not SciTaste experimental evidence or a redistribution grant for third-party components.
