# Changelog

## Unreleased

- Open 0.6.0 adds standalone desktop downloads with guided Codex and Qwen access, optional hub login and on-demand QR pairing. Android and iOS also support direct text chat with personal API keys.

- Open 0.5.1 refreshes paired desks while active, adds Tavi due times and optional browser notifications, and checks Codex profiles on demand before a user previews the next turn.

- Bundle the paired desk launcher in Windows and Linux desktop downloads.
- Share Research Desk across Open 0.5.0 Android, iOS and the station browser. Add Tavi tasks, role chat, scoped prompt skills, opt-in Codex profiles, private posts and optional Research Island access.

- Introduce the Android mobile feature tour in both READMEs and point Open downloads to the matching 0.4.3 app and station.

- Share recent text across paired Android and iOS clients and the station browser. Add opt-in SQLite profiles, single-use QR renewal, and optional account presence for the paired station. Use matching 0.4.3 clients and station.

- Synchronize recent browser conversations on a single personal station. Keep drafts local, check revisions before sending or resetting, and restore completed text on reconnect.

- Include the service hub, skills and station clients in the Linux bundle and probe the extracted package.
- Reuse an installed Linux workbench from the same directory. Show the chat connection command first and keep loopback registration off HTTP proxies.

- Refresh visible device lists every five seconds and show a countdown for station registration codes.
- Add a local health check for the running account and community service.

## 2026-12-31 — Public client preview

- Added a self-signed-by-developer iOS project for station QR pairing, same-chat provider switching and explicit text history review.

- Package Windows x64 0.3.4, Android Open 0.4.2, the pairing launcher and the Linux user installer. Put downloads and the browser demo on both repository landing pages.

## 2026-12-31 — First run and private browser approval

- Add a standard-library starter for a local echo demo, tool detection, optional Codex CLI, hub and Linux station.
- Let a signed-in browser discover and request a private workbench. Require confirmation on the station before granting access. Keep existing manual pairing and presence-only clients available.

## 2026-12-31 — Service hub source beta

- Add a local service hub for Research Island accounts, device presence and revocation, community posts, skill downloads and live notices. Include outbound Python and PowerShell presence clients. Chat and execution permissions stay with each workstation.

## 2026-12-31 — Client platform switching (source preview)

- Continue visible text turns across Codex and Qwen Code with a per-send preview. Android Open 0.4.2 adds a platform panel and Codex model controls. The Linux mobile pairing server can opt into the desktop Qwen configuration without sending credentials to the client.

## 2026-12-30 — Shared conversations preview

- Add opt-in text handoffs, attributed replies and review drafts to paired workbenches. Keep mobile handoffs local to each open client and require confirmation before each model request.

## 2026-12-30 — Linux AI tool settings

- Add local graphical installation, model discovery, sandboxed testing and activation of Qwen Code. Refresh paired workbenches without granting account administration to viewers or chat clients.

## 2026-12-29 — Qwen Code preview

- Add opt-in Qwen Code text conversations to the Linux web workbench, linked Windows client and mobile pairing server. Keep each assistant’s history, drafts and controls separate.

## 2026-12-29 — Codex client controls

- Add model and reasoning effort selection, multi-image input, editable text attachments and progress feedback to the desktop and browser development clients. Keep the existing read-only pairing restrictions.

## 2026-12-29 — Client conversations

- Add copy, quote, edit-as-draft and jump-to-latest controls to the desktop and browser clients. Preserve local drafts and read-only pairing limits.

## 2026-12-29 — README introduction

- Shorten both introductions to focus on how researchers guide their AI assistants.

## 2026-12-29 — Public history and native tests

- Clean historical machine paths and personal commit metadata. Test redacted public inputs in isolated fixtures with pinned digests, keeping original research records and production validation unchanged.

## 2026-12-29 — Continuous integration

- Check desktop and mobile behavior, Windows cross-compilation and shared icons on CI. Separate the native research suite from site and client checks. Summarize native failures while preserving failing status and the full report.

## 2026-12-29 — Desktop and mobile

- Use the SciTaste researcher mascot for application icons, the installer and the workbench.
- Run Windows 0.3.0 locally or sync recent conversations from Linux. Keep drafts intact when the other computer advances a conversation.
- Refresh Android Open 0.4.1 and mobile browser icons.

## 2026-12-29 — Client preview

- Open the paired workbench from the local research desktop. Show the last verified count when current progress is unavailable.
- Add Linux account and device management, Windows x64 SSH onboarding and the separate Android Open QR pairing service. See [client setup](clients/README.md).

## 2026-12-20 — Dependency maintenance

- Disable routine Dependabot version pull requests for Python and GitHub Actions. Security updates remain independently configurable.

## 2026-12-20 — Personal workspace and collaborative writing

- Add a customizable desktop, a seven-dimension research profile and a community local to the running instance.
- Support reference selection, public PDF figure import, feedback and return to an active waiting session.
- Expand the catalogue to fourteen portable skills with research taste iteration, feedback review and manuscript resubmission. Extend paper, figure, handoff and event-wait guidance.
- Keep personal records and manuscript projects separate from skill packages. Document full installation and collaborative revision checks.

## 2026-12-02 — Personal research taste and compact README identity

- Put the researcher's own taste and judgment at the center of the README, project page and package descriptions, with the idea → experiment → paper workflow made explicit.
- Crop the selected mascot without resampling and combine it with the project name in a compact README heading; retain the selected character and cover lettering.

## 2026-12-02 — Researcher project identity

- Adopt the selected pixel researcher with hot coffee and a SciTaste notebook in both READMEs and the static project page, including navigation and sharing metadata.
- Document the generated artwork's provenance and publish the selected image without generation metadata.

## 2026-12-02 — Assistant onboarding and current public status

- Replace stale two-skill README and heavyweight default setup with separate skills-only, workspace and native-runtime paths; add a Chinese quick start and host integration guide.
- Add a standard-library installer for Codex, Claude Code, Cursor and explicit skill roots, with subset presets, verification and guarded managed updates.
- Add portable/Codex plugin manifests and a repo marketplace; no automatic configuration, permissions, MCP servers or hooks.
- Align the static project page and contributor guidance; report inherited historical-contract failures separately from onboarding validation.
- Add a lightweight workspace extra for the NumPy import required by native project metadata; verify in a fresh Python 3.12 environment.
- Add independent no-network installation/handoff CI without weakening the native research tests.

## 2026-12-02 — Portable procedures and private workspace capabilities

- Publish eleven independently versioned, compact core skills. Load task entrypoints first; retain full references/scripts in SHA-bound ZIPs without eagerly embedding companions.
- Add author-authorized diagram reference previews and a local content-addressed figure asset library. Keep source manuscripts, score charts and private figure drafts outside this release.
- Include the prepared generic GPU admission, fixed project runtime, opt-in supervision, authenticated gateway and rebuttal evidence views. Fresh installs carry no managed research or resource credentials.
- Check staged and committed publication content, including reviewed drawing media hashes; local working skills remain unchanged.

## Reading-preserving updates

- Background synchronization announces available local changes without replacing the current page. Explicit sync preserves reading position and expanded evidence sections; dynamic resource widgets keep their local updates. Candidate evidence inspectors show source counts, selection rules and verification limits.

## Minimum-response coverage and shared evidence priorities

- Rebuttal evidence planning: separate complete collection from minimum-response readiness; link shared evidence across reviewers; balance core coverage with bounded, venue-specific rating/confidence weights and explainable effort estimates. The upgraded skill preserves source freshness, qualified-answer boundaries and read-only execution.

## Opinion-to-evidence graph and rebuttal skill

- Add reviewer-specific opinion grids, compound-subquestion states, linked strategy/evidence inspectors and read-only graph navigation. Validate coverage, references and source revisions without equating mapping with resolution.
- Bundle research-rebuttal as a portable procedure with venue-rule binding, frozen submissions, targeted responses, private-audit boundaries and persistent handoff. Project evidence remains private.

## Source-audit updates in author responses

- Display newly reviewed evidence and post-submission reporting corrections separately from frozen manuscript results. Allow project-authored audit states and reviewer-specific evidence notes.
- Preserve browser drafts and source-change warnings. No experiments or conference writes are initiated by synchronizing local records.

## Author-response workspace

- Add project-level Rebuttal navigation, deadline and stage cards, frozen submission artifacts, reviewer-specific slots and concern/evidence mapping.
- Keep venue rules source-bound. Drafts remain in the current browser; count each response, flag likely external links and export internal plain-text drafts. No conference submission or experiment launch.
- Verify registered submission PDF hashes and expose source changes. Public distributions include generic code and synthetic checks only.

## Hardware readings on resource cards

- Show per-device used/total/free VRAM, utilization and occupancy meters in the protected local dashboard. Add sampled host CPU usage, logical cores and host RAM, with missing/stale values marked explicitly.
- Keep host readings separate from container quotas and resource admission. Default coordinator snapshots remain redacted; real measurements and screenshots stay outside public releases.

## On-demand device observations

- Query fixed registered devices on resource-page entry and manual refresh. Coalesce concurrent windows, throttle to one batch per minute and bound sensor concurrency.
- Add a separate live-monitoring switch, off by default, with persisted settings and visible query results. Skip expired access; failed queries retain their original observation age.
- Protect controls with same-origin checks and CSRF; keep observations private and task scheduling disabled.

## Resource reservation dashboard

- Replace the flat resource table with interactive pool cards, utilization
  diagnostics, task distribution and running/reserved/queued lanes.
- Poll the local ledger every 30 seconds, with manual refresh, pause, observation
  age and a session-only change feed. Mark stale and disconnected snapshots;
  preserve filters and expanded task details across view updates.
- Keep project bindings in their existing cards. Dashboard reads never probe
  devices, modify reservations or enable automatic management; public assets
  contain no installation-specific projects, capacities or access details.

## 2026-10-23 — Remaining-memory coordination

- GPU skill 1.5 requires project-side evaluation of remaining memory, complete
  peak budgets, sharing scope and useful throughput before admission. Reuse valid
  sharing authority; record a concrete reason when retaining exclusive use.
- Flag small-budget exclusive reservations separately from inflated budgets.
  Preserve scoped colocation constraints through selection and launch checks;
  support verified own-process resident credit without shrinking existing peaks.
- Keep diagnostics read-only, private observations local and automatic management
  disabled by default. Synthetic checks exercise capacity, identity and isolation
  without remote calls or live allocation changes.

## Authenticated private-network access

- Add an optional HTTPS gateway for private-network or VPN access while the original application remains loopback-only.
- Authenticate pages, assets and APIs, preserve backend CSRF checks, and keep installation-specific login and TLS records private.
- Include a user-service installer and isolated authentication/proxy checks; deployment does not start research tasks.

## Project-owned execution state

- Register source-bound project/run state before GPU admission; compare revisions to prevent competing windows from overwriting each other.
- Separate reservation, a durable launch attempt, real output, scoring, GPU release and scientific evidence acceptance.
- Read explicitly bound local summaries into existing project cards; stale or conflicting state remains unqualified. Optional manager automation stays disabled by default.

## 2026-10-14 — Evidence-driven paper iteration skill

- Bundle research-paper-iteration with sourced project lessons, independent venue
  review tasks and claim/evidence reconciliation templates. Preserve reviewed
  structure when evidence agrees; rewrite and re-review substantive deviations.
- Make core-skill task preparation follow the selected procedure and display its
  workflow. Task packaging does not run reviews, experiments or automatic Taste admission.

## 2026-10-14 — Repository-owned reporting skill

- Bundle portable research-report instructions and templates in skills/catalog.json.
- Add a core-skills workspace, read-only API and CLI for inspecting, downloading
  and preparing complete SHA-bound assistant tasks. Preparation performs no model,
  experiment, remote execution or arbitrary project-file read.
- Preserve current scientific plans and report adapters; packaging this procedure
  does not add the local-only rich-report/screenshot pipeline to the public build.

## 2026-10-12 — Paper-first Writing Taste workflow

- Record the user's complete-draft → venue-review → experiment → evidence
  reconciliation → rewrite/re-review workflow in the existing experience guide
  and maintainer instructions, with a reusable objective review prompt.
- Keep polished manuscript presentation, reviewer-visible evidence conditions,
  actual result provenance and full review history distinct. Preserve existing
  writing/review contracts; no autonomous scheduler, Taste admission, empirical
  effectiveness, review execution or experiment launch is implied.


## 2026-10-12 — Documentation ownership and navigation

- Add one documentation home and module indexes; organize mutable guides by
  responsibility and move completed experiment logs and old delivery plans to
  archive. Preserve source-bound contracts and all existing experiment/config
  bytes. Original long architecture, roadmap and UI documents remain archived.
- Replace accumulating architecture/roadmap/UI logs with concise current guides.
  Project state, scientific acceptance and results remain owned by project records.
- Register documentation ownership and a local inventory/link check; no model,
  benchmark, data acquisition or research execution is triggered by the cleanup.

## 2026-10-12 — Separate native predictions from reviewed metrics

- Document how source-bound experience becomes reviewed Taste and optional skills, with explicitly ineligible synthetic Writing/race templates. This specification does not implement automatic imports, policy learning or branch ranking.
- Add an optional native diagram-parsing view with fixed full-panel continuous precision, recall and F1, separate from custom question-answer accuracy.
- Preserve the prediction summary as completed and unscored; display independent root metrics only after validating the summary hash, full denominator and development headroom contract. Preparation permission grants no paid expansion or publication readiness.
- Separate current-phase costs from the closed historical family, and keep targets, predictions and response bodies outside the product projection. Synthetic projection and desktop/mobile checks cover the new path.

## 2026-10-12 — Safe tool and matched-review progress

- Project optional TextFlow safe-tool and matched-review controls with actual new calls, terminal solver slots, and separate run/family/project accounting. Historical first answers remain references and are never billed as new calls.
- Withhold partial scores; show complete two-arm results, paired comparisons and reviewed root decisions only through safe aggregate allowlists. Preserve prior scientific gates and disclose that equal call ceilings do not imply equal tokens or costs.
- Keep unknown kinds closed and private representations, tool receipts, questions, targets and responses local. Synthetic source-projection and desktop/mobile checks cover these boundaries without model calls.

## 2026-10-12 — Safe diagram development controls

- Add optional diagram candidate and direct-screen, five-arm comparison, and same-representation solver-control views. Show complete denominators, paired readouts, and run/family/project costs without reading private questions, representations, targets or responses.
- Separate new calls from reused historical responses and reference scores. Preserve original results and gates; expand reviewed support, uncertainty and fixed next-action fields without granting scientific readiness or execution authority.
- Keep unknown diagnostic kinds closed, recognize fixed worker identities, and prefer the current candidate action. Synthetic projection and browser checks cover the new paths; fresh installations remain empty and offline.

## 2026-10-12 — Reviewed decision precedence

- Prefer a validated root review over a completed control summary that is still awaiting adjudication. Reject stale reviews with mismatched denominators or scores.
- Keep a failed frozen candidate distinct from an unplanned winning control; show the stop decision in the candidate and result views.

## 2026-10-12 — Paired visual detail controls

- Display two ordinary grid-control arms as one development candidate, separating solver and judge progress and withholding partial scores.
- Require complete arm denominators and settled receipts before showing paired results, with both default-resolution and high-resolution anchors.
- Recognize the fixed-run grid worker without requiring a nonexistent command-line run ID; keep private research inputs and responses local.

## 2026-10-12 — Safe staged visual baseline progress

- Show original-image solving and judge-all progress separately, and expose scores only after complete fixed-denominator results and accounting reconciliation.
- Distinguish provider-default image resolution from an explicit high-resolution strong control, including visual budgets and conditional expansion gates.
- Add synthetic projection and browser coverage; retain an empty fresh installation and exclude private requests, target values and individual predictions.

## 2026-10-10 — Unified SciTaste workspace and CCF A/B submission planning

- Keep SciTaste as the full-workflow project name and prioritize Idea Research &
  Discovery, with shared Scientific Taste across all five stages. Preserve the
  scientific acceptance gates for later stages and existing project evidence.
- Integrate the current rapid-research workspace with the native runtime while
  retaining historical filesystem layouts, origin IDs and project deep links.
- Replace the CVPR-only navigation section with source-bound CCF A/B conferences
  and journals: ten areas, original deadline zones, multiple rounds, filters,
  browser-local shortlists and independent journal provenance. Unverified journal
  dates remain empty. All catalogue reads are local and do not execute research.
- Publish source and curated public reference metadata; exclude credentials,
  private research outputs, raw API responses and benchmark images.
- Preserve legacy list-valued scientific-claim limitations. Update synthetic
  test fixtures for explicit task IDs, current context fields and scorer bytes;
  retain historical protocol hashes and report document drift. Unit conformance
  tests no longer hash machine-owned checkpoint directories.

## 2026-10-09 — Evidence-directed competitive public research

- Add an explicitly bound Native v4 successor. Its model-guided search retains
  strong controls and the public champion, permits one hypothesis-led refinement
  panel before source freeze, and guides fit/prediction cache reuse only under
  exact input/configuration/code identity. Actual caching requires run evidence;
  no additional decision-model API is required.
- Remove premature first-panel completion advice only for this opt-in profile;
  legacy v1/v2/v3 assignments and their serialized policies remain unchanged.
- Freeze two actual Native task-exposed capability iterations on perturbation
  prediction and monthly forecasting. Preserve all historical outcomes and all
  new candidates/failures. Public selection precedes one unchanged-source scoring
  execution; post-confirmation retuning and hidden-winner substitution are barred.
  Actual selected-primary errors decrease by 8.6% and 12.2%; unchanged forecast
  sources reduce MASE by 12.9% on 1,000 separately reserved series. These combined
  capability gains are not isolated Taste efficacy or a new framework ranking.
- Extend exact forecast-output recovery only under an explicitly bound cached
  layout. Preserve the successful inference, original collection failure and
  every auxiliary file. Explicitly separate two timing diagnostics while verifying
  exact dtype/shape/array-byte identity of all four scientific output fields;
  score all declared unchanged target predictions without
  rerunning source or selecting a hidden winner. Reserved-series checks wait for
  terminal research before scoring. Publication and original completion remain
  separate from the recovered predictive outcome.
- Keep project progress synchronized with actual outcomes through the normal CAS
  interfaces. Revalidate document models before publishing and summarize receipt
  references through result manifests within the existing twelve-link bound;
  preserve the previously unreadable overlong index in the existing archive.

## 2026-10-09 — Source-aligned complete research and recoverable proposal metadata

- Add an original temporal gas-sensor task with training-only parameter fitting,
  separate public selection and five one-time confirmation batches. Preserve
  missing classes, complete multiclass proper scores and all declared failures.
  This task is not the source's supervised online-ensemble protocol.
- Prospectively assign OFF/original-source/Taste Native trajectories under one
  harness, and genuine pinned external frameworks before confirmation outcomes.
  Keep inherited session settings, source-projection limitations and operational
  interventions explicit; no Jev access is required and no superiority is inferred
  from assignment, execution or a completed paper.
- Reject unknown scientific-probe references at Native's existing bounded model
  correction boundary before selection. Optional operational metadata does not
  create scientific authority. Preserve the actual interrupted original and
  charge continuation to its original budget; do not rewrite its score as success.
- Retain first manuscripts before review, extract bounded scientific assertions
  without outcome evidence, and assess them through separately bound model roles.
  Keep the fixed scientific-obligation denominator separate from atomic counts.
- Losslessly column-pack complete sensor confirmation scores for bounded review
  and revision inputs. Preserve every method, context, class vector, failure,
  timing and provenance value; do not silently remove scientific controls.
- Close future Taste applicability-condition schemas over each actual source
  case and current fact identifiers after real malformed-transfer rejections.
  Do not repair historical replies or relax scientific applicability gates.
- Resume the actual MLR coding thread and unchanged upstream paper writer for
  separately charged post-READY delivery only. Frozen submissions are read-only,
  original failures stay immutable, and prior recovery requests consume the
  original allocation; no completed scientific experiment is repeated.
- Seal actual external terminal markers and original papers separately from
  delivery/export outcomes. Render/register the real MLR recovery manuscript
  without an additional model writer. Complete Native's actual independent
  review/author revision/PDF flow while scientific concerns remain open.
- Preserve pending advisory replies across exact-byte lossless sensor display
  upgrades and unrelated project revisions; retain failed attempts and do not
  grant stale project execution authority.

## 2026-10-08 — Dynamic tool procedures and source-bound delivery

- Add explicit Native v2/v3 typed operational composition, failure-driven controller
  return and exact-source atomic dependency handoff; retain per-tool permissions,
  isolation, scientific interpretation boundaries and experiment accounting.
- Expose new-assignment harness selection without modifying frozen v1 plans.
- Retain actual paired research failures and unchanged-source charged recovery;
  record equal 28-condition primary outcomes with 40 versus 30 total model replies.
  This is narrow execution evidence, not Jev evaluation or causal Taste improvement.

## Independent-task mainline — 2026-10-08

- Separate fixed scientific obligations, atomic claim support, operational
  reproduction/cost and ordinal novelty judgments. Bind a new three-original-paper
  post-outcome assessment and limited known-error/style/omission instruments;
  retain old category grades unchanged. Add six-family scientific-question and
  discriminating-control contracts without retroactively upgrading consumed
  experiments. Execute original pinned MLR-Bench evaluator definitions via a
  source-bound session transport and disclosed media/input adaptations. Run a
  public-data geometry ranking/permutation control with a separate MAGSAC++
  reference; no new hidden confirmations or framework trajectories are implied.

- Complete fresh prepared-source quality, grounded abstraction and two independent
  session reviews for conditional probability-evaluation experience. Prepare an
  eight-case successor without changing or activating the closed cohort's library;
  retain instruction/schema conformance limits separately. Freeze Native proposal
  formation independently from Taste action selection, including cycle/continuation
  propagation and actual offered-experience receipts. Intentional intrinsic choice
  is not an abstention or runtime failure. This enables a future prospective
  mechanism study; it does not establish coverage, adoption or scientific benefit.
- Close the six prospective genuine-framework development cohorts: eighteen
  original assignments, twelve complete original selected-primary confirmations,
  fifteen common first-paper assessments and three missing originals. Finish the
  actual perturbation and population OFF paper/review/revision/PDF trajectories;
  all scientific concerns and null/adverse observations remain visible. Integrate
  six-domain system outcomes, full ordinal rubric and retained applicability into
  the eight-page manuscript/thirteen-page supplement. Of 61 admitted original
  post-proposal deliberations, 59 abstain and only two select same-source PDE
  experience; these observations exclude pre-proposal exposure and prove neither
  adoption, causality nor weak-model attribution. Prioritize applicable experience
  and controlled mechanisms, not repeated closed runs, artifact counts or full tests.
- Seal actual fifth-task population outcomes, preserving Native interruption
  and MLR-Agent's pre-inference export rejection. A separately assigned Native
  report continuation inherits its existing confirmation through exact source
  and ancestry checks; it never reruns confirmation or replaces the original.
  The sixth Native task completes real experiments, seven-procedure confirmation,
  manuscript and fresh review; genuine MLR-Agent starts on its frozen task.
- Route tool-argument errors through the existing single bounded proposal-format
  repair before execution. Require a real model correction, not a local alias.
- Carry complete population evidence into review through lossless group-column
  packing: all 24 method/population records and 264 groups reconstruct exactly,
  including nulls and qualifications. Only a pre-model input failure may resume
  once under the same review identity/old clock. Perturbation aggregate views bind
  omitted condition-level display to the original while preserving all methods.
- Revalidate historical nested computed fingerprints when resuming a retained
  Taste request; new requests serialize input fields only. Preserve the actual
  Native schema interruption and stale-revision rejection rather than overwriting
  them as success, and continue scientific state in a separately assigned run.
- Seal population/perturbation outcomes through the existing failure-inclusive
  collector. Verify paired condition/person identities without publishing private
  person-level outcomes or rerunning inference. First-paper assessment can retain
  genuinely completed inference alongside its original failed score collection;
  this never promotes failed confirmation to successful scoring.
- Materialize the sixth independent candidate from the verified Norman source,
  separating whole perturbation conditions and fitting-control-only readouts.
  Independent conditional review and follow-up admit one bounded comparison;
  freeze genuine three-system and matched OFF assignments before outcomes.
  Keep additive/amplitude controls, non-identifiable mechanisms, source-scope
  differences and mixed redistribution rights explicit. Native actually starts.
- Close all three genuine M4 research-to-paper trajectories and Native ON/OFF
  independent review/revision. Preserve ARC verifier rejection/build failure and
  original collection failures; the adverse matched OFF observation is not a
  Taste benefit. Integrate four-domain evidence in the eight-page main text.
- Repair an actual Native interruption: reject an unknown optional skill hint
  without discarding its otherwise admissible research action. Keep trusted
  execution guards unchanged and continue separately from the original failure,
  inheriting the original wall clock including offline recovery gaps.
- Admit the fifth prospective independent ACS task after closing its specific
  malformed-output ledger blocker. Retain every declared method/population and
  missing primary, including corrupt NPZ containers; source/private integrity
  remains fail-closed. Add a separately frozen population execution route rather
  than mutating active forecast/physical runtimes. Freeze genuine three-framework
  and exact-asset OFF assignments before any task outcomes.
- Advance real M4 research: Native's fifteen-procedure frozen confirmation,
  MLR-Agent's native manuscript, ARC's genuine sandbox experiments and the
  prospectively frozen OFF execution. Preserve ARC/MLR scoring-collection failures;
  separately reuse their exact already-produced predictions, never rerun source
  or promote a recovery to original successful delivery.
- Publish actual cross-task evidence through canonical project documents and the
  submission plan. Three-family results and the adverse Burgers Taste comparison
  enter the manuscript; original missing outcomes and secondary manuscripts keep
  separate denominators. Scientific efficacy and publication quality remain open.
- Retain the matched Burgers no-experience result, whose public-selected spectral
  primary outperforms the Taste trajectory's finite-volume primary. Bind equal
  task assets, skills, harness and target identities without converting one
  adverse pair into a causal claim or repeating searches to obtain a win.
- Preserve an M4 collection failure after successful frozen inference. A separate
  score-only recovery verifies every original output hash and all eighteen
  declared target procedures; public/diagnostic extras stay retained. No new
  prediction, source edit, primary reselection or original-failure replacement.
- Acquire four official Census ACS person archives (227 MB), construct
  household-disjoint public/private populations and proper-score/group diagnostics,
  and execute three ordinary public-only controls. Preserve the original blank
  numeric-token parser failure and unchanged identity allocation in a distinct
  corrected pack. Local research rights do not authorize public redistribution;
  independent task admission and top-venue quality remain separate.
- Permit explicitly bound ARC reporting continuations to expose the original
  executed confirmation to an independent paper judge. Verify the ancestor,
  original failure/launch and feedback hashes; never fabricate a new execution
  receipt or promote the original stopped workflow to completed.
- Complete the actual Burgers Native research report, six scientific figures
  and nine-procedure confirmation on 200 new initial identities. Keep unstable
  learned controls and negative findings; frozen-source execution does not certify
  formal admission or Taste benefit. Original ARC confirmation also completed.
- Preserve the ARC native stop caused by an oversized evaluator attachment.
  Add an explicit original-clock/checkpoint continuation and a bounded aggregate
  evidence view retaining all method/context scores, failures and qualification
  flags. Omitted unit-level display is disclosed and the full receipt remains
  hash-bound; no scientific source repair or repeated confirmation is authorized.
- Keep a batch observer from replacing the project's cross-task submission plan
  and next steps. Replace only one bounded latest-batch observation, retaining
  the overall phase and append-only project-document history.
- Close the genuine HPatches three-framework native paper endpoints and common
  first-paper assessment. Preserve ARC's original confirmation delivery gap;
  a separately bound adapter executes its exact first completed native submission
  without changing source, original paper or feedback. Matched Native ON/OFF
  chooses the same primary and has zero increment on both scene conditions.
- Independently reject a source-derived deployment recommendation not supported
  by PDEBench's actual purpose. A new source-grounded evaluation-policy contrast
  passes two independent reviews and forms a seven-case library. Preserve its
  original timing-import failure; recovery adds no fabricated review duration.
  Freeze prospective Burgers three-system and OFF assignments; launch genuine
  Native and AutoResearchClaw research, not a supplier role-playing a framework.
- Retain independently rejected M4 v1 normalization and its raw outputs. Before
  framework assignment, author v2 input-only RMS handling and equal-series loss
  controls, retaining loss/regularization confounds. Independent follow-up admits
  one bounded comparison, not scientific-effect or top-venue certification.
- Add explicit unchanged-paper advisory import for a retained review reply blocked
  before consumption by an unrelated project revision. Original failed attempts,
  request, reply and verdict remain unchanged; no runtime acceptance, experiment
  authority, new model response or renewed budget is inferred.

- Acquire official QM9 structures/exclusions and author-linked HPatches sequences;
  construct label-blind molecular and scene-group splits before research outcomes.
  Add strict outcome scoring with complete identities, joint declared controls,
  explicit geometric failures and scene-aware reporting. These are authored tasks,
  not source leaderboard replications or a certified formal benchmark release.
- Route the QM9 pack to genuine pinned Native, AutoResearchClaw and MLR-Agent.
  All three frozen programs and prospectively frozen Native OFF completed private
  confirmation. Native ON/OFF completed independent review and actual revision;
  all three frameworks delivered native manuscripts. Scientific review still
  rejects the Native task papers. Model suppliers serve emitted requests only; no provider token,
  price, backbone identity or positive Taste effect is inferred.
- Freeze a five-case source-reviewed successor without changing the old library.
  Retain source-format rejection and timestamp-import failure; independent votes
  are unchanged by lossless import recovery. Force/energy experience is not an
  electronic-gap recipe merely because both concern molecular geometry.
- Extend the canonical submission plan with actual mainline evidence and correct
  stale manuscript completion. HPatches adds a training-free subject candidate;
  its independent task review admits a bounded comparison; a PROSAC-derived
  six-case successor passed grounded abstraction and two independent reviews.
  All three genuine systems are active; Native has completed joint confirmation
  of twelve procedures. No geometric Taste gain or completed external batch is
  inferred. Geometry assignments require one primary
  procedure before source freeze; scientific controls cannot become a best-private
  system score. Add common pinned CPU OpenCV support and the actual task route.
- Preserve two Native post-result collection failures caused by concurrent project
  updates. Bound optimistic metadata retries, retain changed-Idea/integrity guards,
  and recover derived candidates only, without rerunning scientific execution or
  assigning preference credit. Revalidate an identical source-quality response
  after a project-metadata-only rejection; source, exact request and original raw
  response remain unchanged and no new model response is generated.
- Acquire the official CC BY 4.0 PDEBench Burgers file and verify its full MD5
  and pinned mirror SHA. Build initial-identity-separated early-fit/whole-rollout
  data, retaining the first source time-axis failure and a distinct aligned v2.
  Execute five ordinary public controls and retain unstable learned rollouts as
  missing complete outcomes, not imputed successes. Add source-bound physical
  diagnostics and a versioned confirmation route without changing active frozen
  geometry code. Task admission and actual-system evidence remain separate.
- Complete the genuine HPatches Native report, independent review and actual
  revision/PDF, while preserving reject and pending scientific concerns. Recover
  oversized review input through lossless JSON whitespace compaction; every field
  and numeric token remains available. MLR-Agent also delivered its native paper;
  prospective matched OFF is executing, not yet an established Taste effect.
- Author an identity-grouped original M4 monthly candidate with training-history-only
  fitting, strict complete-series MASE and offline forecast replay. Retain the
  catastrophic finite normalized-pooling control; this is not a system score or
  benchmark quality certification. Add future-task native-layout delivery adapters,
  without changing the running HPatches confirmation contract or manufacturing
  missing baseline artifacts.
- Continue source abstraction after metadata-only concurrency rejection using the
  exact retained response and unchanged source, within the original deadline.
  Preserve the original failure, reuse the qualified source receipt and require
  fresh independent abstraction reviews before any successor is prepared.

## Evidence-responsive review continuation — 2026-10-07

- Route `ADD_ANALYSIS` feedback to retained-evidence scientific work even when
  new-evidence/training flags are false. Neither revised wording nor routing closes
  a concern. Prepare a distinct, bounded Native task from an actual bound paper
  flow and explicit own-run public inputs; keep original scored assignments intact.
- Supervise a prepared source through quality, grounded abstraction and independent
  review to a separately frozen successor. Reuse verified receipts without new
  inference; do not reset allocations, replay ambiguous phases or activate a library
  automatically. The first retained-source replay preserves the four-case bytes.
- Exercise the new inquiry policy in a prospectively frozen CPU review-followup.
  Actual paired/tie-rule computation, evidence-responsive hypothesis updates,
  report/review/revision/PDF completed in 27.39 minutes. Six consultations abstained;
  no inquiry packet was proposed. The independent reviewer substantially accepts
  the numerical response but rejects contribution/significance. No Taste gain,
  formal admission, extra API/GPU or full-suite result is inferred.

## Inquiry transfer and new external research execution — 2026-10-07

- Connect opt-in Native Tool Intelligence to bounded, evidence-linked experience
  maintenance handoffs. Deduplicate missing-pool/inapplicable/uncertain gaps and
  expose them to the next existing proposal; preserve library immutability and
  distinguish pending actions from automated execution or qualified admission.

- Add a source-linked inquiry protocol: all transfer premises are explicit;
  unknown assumptions can motivate declared discriminating probes but cannot
  establish recipe eligibility. Exact observation anchors and failure exclusions
  preserve evidence boundaries; the original action gate is not relaxed.
- Bound the new source projection without truncating transfer conditions, and
  keep legacy/running proposal policies unchanged. Wire the opt-in policy into
  Native proposal admission, closed source/probe validation and source snapshots;
  query the evolving question/gap in this mode only. A new prospective assignment
  and outcome evidence are still required before claiming scientific effects.
- Launch real Native, AutoResearchClaw and MLR-Agent on the unchanged official
  MLR-Bench data-practice brief; publish failure-inclusive live project progress.
  Model suppliers do not replace framework controllers. This resource-limited
  external transfer is not formal SciTasteBench admission or demonstrated efficacy.

## Same-source whole-research mechanism study — 2026-10-05

- Add opt-in, campaign-bound verbatim source context as an internal Native control.
  Validate original text and passage digests, reject invented quotes and execution
  authority, and retain the shared 12,000-byte ceiling. Defaults stay unchanged.
- Prepare one real microscopy-family OFF/raw-source/conditional-Taste development
  study. Raw and Taste receive the same original source texts; all conditions share
  task assets, harness, skills and total lifecycle ceiling. Extra Taste deliberation
  consumes that ceiling; this is not isolated abstraction-only attribution.
- Retry prospective capture on a mixed Idea/project revision caused by concurrent
  run registration, without relaxing provenance checks. Preserve the actual
  pre-model startup failure and explicitly separate its recovery from original
  assignment completion. No closed scientific cohort is rewritten.
- Bind microscopy confirmation-runtime source bytes in future campaigns, extending
  the existing guard without replacing already consumed confirmation evidence.
- Carry oversized microscopy evidence through review and author revision as a
  source-hashed scientific view: retain every procedure/budget mean and core
  field-level measurements, explicitly mark omitted details, and reject unknown
  oversized formats. Reuse the independent review on one bounded pre-request
  revision-input recovery; never regenerate a better scientific verdict.
- Support paper provenance for an explicitly bound pre-model startup recovery,
  without accepting arbitrary same-campaign runs or replacing the original failure.
- Seal all frozen procedure curves and render within-study scientific questions
  separately from restoration performance; internal controls remain ablations,
  not external-framework comparisons or formal benchmark assignments.

## Complete-research synthesis and external topic transfer — 2026-10-04

- Add sealed episode synthesis that binds original task assignments, manuscripts,
  result scope and separate recoveries. Failures remain in the denominator;
  development results cannot be promoted to formal or selected by favorable metric.
- Support prospectively assigned Native/AutoResearchClaw/MLR-Agent comparisons on
  exact official MLR-Bench topic bytes, with optional reviewed Native experience,
  bounded metadata transport and original whole-lifecycle resource ceilings.
- Produce the two-task/six-episode synthesis and retain original missing/failed
  confirmations independently of input-only recovery. Include explicitly scoped
  observations and the adverse reviewer-shift selector contrast in the manuscript;
  unmeasured decision/review layouts move to supplementary material.
- Resume retained Native model handoffs automatically within the original paper
  budget instead of treating exit 75 as a failed cycle. Preserve already stopped
  delivery and explicit recovery; scientific rejection is not retried.
- Permit asset-free official research topics without weakening authored task-pack
  checks. Record manuscript timepoints and original delivery failures; optionally
  assess first complete papers without substituting later revised/recovered work.
- Bind lifecycle response counts to the terminal receipt, not a subsequently
  growing recovery exchange. Retained early seals are not silently rewritten.
- Add source-bound claim-consistency diagnostics with blinded expectations,
  counterbalanced wording and fresh session roles. Keep numerical/inferential
  correctness separate from human calibration of novelty or complete-paper quality.

## Public confirmation inputs and paper provenance — 2026-10-04

- Declare the identical public reviewer-shift protocol in future confirmation
  mounts; legacy five-file contracts and consumed source snapshots remain unchanged.
- Add a narrowly scoped confirmation-only recovery for the two retained missing-
  protocol failures: unchanged frozen source, the same five inputs plus public
  metadata, offline CPU execution, a separate budget and preserved original scores.
- Supply verified own-arm public execution/scoring receipts to future Native paper
  review and revision. Distinguish frozen execution from formal admission and
  scientific approval; check source/output hashes without reading private labels.
- Preserve the exact evidence set of an existing paper cycle on resume. Bounded
  supplementary review artifacts cannot discover resource credentials or grant
  experimental authority.
- Support explicit native-stage figure roots in manuscript export. Ambiguous or
  missing assets remain errors; no recursive selection of stale charts is allowed.
- Close the authentic three-system cohort and reuse byte-identical earlier grades,
  retaining failed confirmations and the separately assessed no-Taste ablation.
- Clarify future source-quality prompts: copy decoded field substrings, require
  dimension-compatible supports individually, and avoid redundant table repetition
  without dropping adverse evidence. Schema and scientific acceptance rules stay
  unchanged; original rejected replies and explicit format-only recovery remain.
- Add typed session-reply serialization that excludes read-only computed receipt
  fields before a new reply is authored; scientific fields and node validators
  remain intact, and retained replies are never silently normalized or overwritten.

## Prospective natural-shift research — 2026-10-03

- Add bounded, source-bound official WILDS Amazon acquisition and deterministic
  reviewer-level task construction, preserving research-use restrictions and
  excluding all official unlabeled partitions from supervised training.
- Execute unchanged frozen researcher procedures in a label-hidden confirmation
  sandbox; validate complete five-class probability/ID coverage and report overall
  accuracy separately from the official user-level tenth percentile.
- Freeze a same-asset Native no-experience ablation before external-system outcomes,
  sharing skills, harness and total ceilings without duplicating external runs.
- Qualify and abstract original accepted JTT/D3M sources, retaining paired independent
  AI reviews and conditional boundaries; no task applicability or gain is certified.
- Forward optional Taste proposal/decision context from project lifecycle to Native
  execution, preserving legacy defaults and frozen execution contracts.
- Recognize source-bound ProjectCycle paper delivery in failure-inclusive result
  collection, retain the distinction between a delivered segment and a recursively
  completed project, and count actual Native session-exchange responses.
- Continue paper revision automatically after bounded session-review advisory
  recovery: revalidate unchanged paper/packet bytes and semantic obligations, retain
  the original rejected invocation, and never renew experimental authority.
- Advance the project-owned internal delivery target to October 9 via the normal
  version-checked submission-plan interface, without changing official venue dates.

## Native skills and execution intelligence — 2026-10-03

- Bind six scoped first-party research procedures and a verification policy into
  future Native execution plans, while preserving old frozen plans and runs.
- Carry route advice in the existing proposal request; derive effects independently,
  retain exact argument/profile receipts, and enforce launcher-owned authority,
  isolated code execution and protected-input mounts without a second routing call.
- Distinguish skills (procedure), Taste (scientific choice) and harness (execution)
  in the method; include Generation as Content as a typed parallel interaction plane
  and delimit policy-level RSI from engineering self-iteration.
- Exercise a bounded CPU-only MLR-Bench-topic Native research-to-paper assignment
  with session model roles. It remains previously exposed development evidence,
  not a formal framework comparison or a demonstrated scientific improvement.
- Preserve exact proposal/selection inputs across future known pre-tool waits;
  recheck real execution deadlines without repeating the consumed proposer input.
  Allow explicit source-bound report-only disposition after a terminal session
  interruption, preserving failed outcomes and unanswered requests without replay.
- Fix Markdown table rows beginning with literal artifact-link brackets so TeX
  does not interpret them as the preceding row's spacing argument. Retain failed
  paper bundles and reuse successful bound report delivery rather than rerun research.
- Compact oversized canonical planning state structurally, preserving its complete
  active scientific frame, typed hypotheses/claims/concerns and original source hash.
  Permit one explicit session-design format compression after output-size rejection,
  retaining the original rejected reply, evidence anchors, identifiers, selections,
  budgets and original lifecycle deadline. Scientific rejection is not retryable here.
  A rejected session plan now terminates with a planning gap rather than waiting for
  a prohibited API retry merely because an empty gap registry exists.

## Whole-task weight-space research — 2026-10-02

- Add official-CIFAR subject generation on the isolated remote 4090 resource,
  matched training-exposure receipts, and a separate staged weight-space research
  task. Subjects are trained small CNNs, not the autonomous research backbone.
  Failed CUDA/optimizer attempts remain distinct; no accuracy-based checkpoint
  selection or benchmark-task inflation from models/pairs/seeds is permitted.
- Add calibration-only fitting, label-redacted confirmation, exact prediction-ID
  coverage and joint predeclared-method scoring for this task family. CPU references
  establish asset feasibility, not an external-framework or Taste-effect result.
- Allow prospective pinned MLR-Agent assignment in the same genuine Native/ARC
  campaign, with common assets and lifecycle ceilings. Preserve its real coding CLI,
  native stages and absence of a post-paper review; model aliases do not attest the
  session backbone. Legacy two-arm and Native-only ablation defaults are unchanged.
- Detect a missing source-projection context role before wasting qualification on
  an abstraction that cannot be grounded. Existing consumed projections, source
  qualification and transport failures are preserved; no source evidence is invented.
- Add explicit operator-observed ARC launcher interruption closure: verify no live
  worker and the unchanged clean pin, retain unknown termination cause, and resume
  only a separately bound native prefix within the original remaining allocation.
- Permit early assessment of sealed terminal manuscripts without dropping pending
  or failed assigned arms. Exact-input assessment reuse avoids grading the same
  manuscript again when the full comparison closes; partial results stay partial.
- Supervise original Native research deadlines across offline resume gaps without
  editing a consumed runtime. A forced stop is explicitly observer-authored,
  retains missing scientific outcomes, and does not create a fresh paper budget.
- Reduce future Native proposal duplication losslessly, keeping exact pending
  session prompts across waits and charging inactive resume gaps. Partial excerpts
  never stand in for full scientific observations; consumed cohorts stay unchanged.
- Allow verified observer-stopped Native runs to deliver retained reports only,
  preserving pending/unconsumed responses, original failures and remaining budgets.
  No research action is resumed and no native success receipt is fabricated.
- Register deterministic portable exports of terminal real-framework manuscripts,
  binding original paper/figure bytes and retaining original grading authority.
  Registration recovery reuses the successful render instead of compiling again.
- Recover unchanged, artifact-bound read-only paper advice after unrelated project
  revision conflicts; retain the rejected runtime invocation and leave executable
  node authority unchanged. Explicit paper-cycle recovery reuses completed reports.

## Source acquisition follow-through — 2026-10-02

- Add frozen opt-in conditional Taste context before hypothesis/action proposal,
  retaining post-proposal applicability and abstention as a distinct gate. Hide source
  outcome labels and keep legacy defaults; no efficacy claim follows from this entry point.
- Bound source-heavy decision views without rewriting executable actions or losing late
  task constraints. Preserve latest explicit workspace reads, complete source hashes,
  and untouched measurements/errors. Capture new Native module bytes before first action.
- Preserve original microscopy failures and complete report-only Native paper recoveries
  within their original ceilings; no experiments or frozen confirmation programs are rerun.
- Bind optional session request-ID echoes and ARC schema markers strictly; record ARC's
  consumed reply bytes before validation. External recovery charges repair gaps and
  resumes the real framework's stage instead of changing scientific decisions.
- Keep live progress separate from sealed manuscript grades, preventing a recovered
  revision from silently receiving an earlier paper's independent assessment.
- Retain separately hashed supplementary evidence during source extraction intake;
  qualify, abstract and independently review the official single-observation
  denoising source. Compile an explicitly separate two-source development library
  with paired review/quality hashes, rejecting repeated case identities. Related
  papers are not independent empirical confirmations or cross-domain coverage;
  the closed microscopy library remains unchanged.

- Recover report-to-paper delivery with an explicitly named appendix partition:
  preserve all source text and hashes, retain raw experimental records in a registered
  companion artifact, and keep scientific main text bounded. Delivery recovery uses
  a new paper identity, retains the failed build/command, and inherits the original
  wall and response ceiling; it never repairs research algorithms or confirmation.
- Distinguish failed frozen confirmation from ongoing or completed paper assessment
  in the existing project-progress projection; missing target metrics stay missing.
- Clarify future frozen submission bundles and microscopy prediction-directory
  scope after the original OFF/ARC confirmations failed before private scoring.
  Runtime-generated helper modules must be included; auxiliary NPZ fit artifacts
  belong below a separate subdirectory. Existing campaigns, freezes, failures and
  absent scores remain unchanged; no additional general-purpose test gate is added.
- Admit one source-only qualified, independently AI-reviewed noisy-target precedent
  into a separate development library. Start prospective Native OFF/ON microscopy
  alongside the existing real ARC assignment; shared assets and total limits are
  verified by content hash, with Taste calls charged to the same reply allowance.
- Bind new campaign Taste OFF/ON and exact library/profile hashes before execution;
  reject late activation or mutated libraries. Support Native-only ablation freezes
  without assigning or duplicating an external framework run.
- Keep quality-node context source-only; session output bounds remain runtime
  constraints. Expose canonical review-request identities to avoid raw-file versus
  model-canonical transport hash confusion, without changing scientific verdicts.
- Preserve long complete-task evidence as linked, bounded Taste facts instead of
  disabling consultation on a per-fact length error. Retain the original fallback
  records and both source versions; resume the pre-tool checkpoint with repair
  time charged to the original ceiling, explicitly excluding it from clean
  prospective Taste-effect attribution.
- Bind full-text extraction provenance and exact source/projection bytes separately
  from scientific source qualification. Reject mismatched provenance before writing.
- Distinguish accepted model invocations, qualified sources, produced abstractions
  and library admission; nested phase names no longer collide as project run IDs.
- Add reusable independent session-review preparation/import/finalization, retaining
  fresh-session evidence without pretending model/provider diversity or human review.
- Retain both unqualified uncertainty-source attempts. Missing empirical details
  and an oversized response do not become accepted Taste; active libraries stay frozen.

## 2026-10-02 — advance ready whole-task comparisons

- Close the molecular recovery cohort failure-inclusively: Native completed frozen
  confirmation/report and AI assessment; its internal paper cycle exhausted the
  shared budget. ARC stopped at its no-metrics writing guard. Archive the existing
  Native report as TeX/PDF with three figures, without extra research or model calls.
- Synchronize Native wall accounting before proposal/selection, including model
  waits; session waits cannot extend the original execution deadline. Future
  comparison preparation reserves paper time inside the same total ceiling,
  with unchanged upstream ARC scheduling explicitly disclosed. Old assignments stay frozen.
- Bind report import to the exact registered result artifact rather than common
  `delivery` basenames; actual archive import succeeds without replacing current paper.
- Project related recovery assessments only onto the matching campaign/run assignment;
  retain original failures and expose deviation receipts alongside recovery status.
- Clarify future molecular exports: public `frame_id` already contains source
  `old_indices`; do not demand a nonexistent extra mapping. Retain the live cohort's
  original bytes and data-interface ambiguity rather than retroactively repairing it.
- Retain upstream blocked-draft markers as failure artifacts, not manuscripts;
  cancel the invalid pending assessment and collect null outcomes separately.
- Prepare the genuine Native/ARC microscopy assignment; connect its unchanged-source,
  one-budget offline execution to common confirmation and paper assessment. Keep
  five capture-budget endpoints separate, and retain pre-score prediction hashes.
- Resolve assessment frozen-source evidence through the actual assignment, including
  separate recovery paths; never attach the original arm's submission to recovery.
- Bind microscopy's existing narrative obligations to a public claim-level rubric
  before execution without changing source data. Permit an explicitly retained late
  model reply on a byte-identical native retry, preserving its original timeout,
  request consumption and author rather than generating the same code again.
- Preserve original molecular interruptions and resume separately with inherited
  scientific files and consumed resources. Initialize Native session error logs;
  do not bypass the rejected scientific-update rules or rerun completed experiments.
- Bound unconfigured metadata connect/read requests in declared ARC recovery runtime;
  retain unmodified upstream stages/retries and reuse only byte-identical accepted
  model inputs with explicit receipts. Recovery confirmation binds its actual run
  contract and has a separate output directory, never the original arm's result path.
- Start genuine Native/AutoResearchClaw molecular research immediately after task
  provisioning, with active frozen confirmation and original-budget paper continuation.
- Close the second real-framework integration deliverable with retained MLR-Agent
  execution/assessment and Native delivery evidence. Preserve absent native stages;
  completing integration does not certify scientific quality or a system ranking.
- Supply the CLI logging default for modular commands; the actual project-plan update
  now succeeds without bypassing revision/evidence checks or running a test matrix.

## 2026-10-01 — microscopy research task and second-system closure

- Verify actual FMD source archives, preserve one failed download and exact-artifact
  recovery, and materialize disjoint input/reference whole-FOV research assets.
- Add per-FOV reconstruction endpoints, reference-half and frequency diagnostics;
  enforce source freeze and one query budget per offline inference process. Keep
  finite-noise reference limitations and derivative CC BY-SA attribution visible.
- Complete fixed authoring controls, retaining the initial output transport failure
  and reusing its completed predictions in separate recovery. Extend genuine paired
  research provisioning/confirmation/collection to molecular force/risk tasks.
- Complete real MLR-Agent native graph research/confirmation/paper and an independent
  assessment. Disclose upstream reuse of its existing CLI-written paper, absent native
  post-paper review, unverified backbone/usage and developmental comparison scope.

## 2026-10-01 — executable molecular research candidate

- Acquire and verify the official rMD17 source; inspect exact molecular members,
  source-index chronology and provenance without counting frames as research tasks.
- Materialize one staged research family with strict 800 fitting + 200 calibration
  force labels per context, source-index windows, redacted queries, code freeze and
  joint primary/control confirmation. Never export old noisy source targets.
- Add exact force-vector coverage and selective-error endpoints, label-blind risk
  ties, rejected/tail error and evaluator-only temporal diagnostics. Separate physical
  consistency from accuracy and parameter-free inference from label-free inference.
- Execute fixed authoring controls once per phase offline; preserve adverse reference
  accuracy, with no new framework outcome or formal-quality claim. Publish project
  resources through the existing bounded document/runtime interface.

## 2026-10-01 — genuine MLR-Agent execution transport

- Connect pinned MLR-Agent's native stages and actual Codex coding CLI to local
  session-authored model messages/tool requests. Preserve native framework control;
  reject fabricated tool outputs and undeclared tool calls.
- Retain request-bound SSE/chat evidence with unknown usage and model identity.
  Isolate workspace, credentials and GPU devices; preserve the initial missing-
  dependency failure and charge its overhead to a separate recovery assignment.
- Bind the existing public graph task and independent confirmation service to a
  post-hoc development assignment. No formal ranking, new independent task or
  nonexistent native review/revision is claimed.

## 2026-10-01 — generic submission delivery planning

- Clarify all dates as latest-completion limits, never not-before/start gates;
  expose ASAP dependency routing and advance ready work without calendar waiting.

- Add project-owned internal targets, responsibility, deliverables, dependency DAG,
  evidence-bound completion and deadline-aware optional-work deferral. Preserve
  authoritative venue dates, project isolation and optimistic revision control.
- Add `project submission-plan set/status`; new projects have an explicit unconfigured
  plan scaffold. Canonical manifest, one human view and bounded single-file history
  do not authorize experiments or assert publication/submission readiness.
- Establish the self-development ten-day scientific delivery plan; separate ordinary
  platform functions from Scientific Taste claims, benchmark evidence and supporting
  Tool Intelligence/Generation as Content planes. Preserve old packages in one history
  document and update bounded five-phase project summaries without rerunning experiments.

## 2026-10-01 — real framework graph-task execution

- Collect actual Native and ARC task papers and separate independent assessments;
  retain ARC's missing confirmation despite native pipeline completion. Single
  development-task AI grades do not establish scientific or framework superiority.
- Bind frozen public task assets to Native and pinned AutoResearchClaw; keep actual
  framework control flow with session-authored model responses only.
- Isolate workspace shell commands and execute frozen confirmation programs offline,
  with private labels outside researcher mounts and joint primary/control scoring.
- Preserve startup failures and charge recovery overhead; connect experiment closure
  to paper delivery and independent rubric assessment without imputing missing scores.
- Generalize project progress beyond the previous SCSL label; keep objective
  confirmation separate from paper ratings and framework completion.
- Support campaign-bound short ARC titles with unchanged full-task stage attachments;
  preserve the stalled original assignment and charge a separate mapping recovery.
- Distinguish required joint NPZ predictions from auxiliary JSON logs, retaining the
  original admission failure and scoring existing predictions without scientific reruns.
- Scope nested Native delivery registration to its owning lifecycle so separate
  tasks do not collide on the common directory name `delivery`.
- Recover unchanged session revision advice from the legacy byte/token admission
  mismatch with source/evidence binding and an explicit byte limit; preserve the
  rejected invocation and open scientific concerns, without new model calls.
- Future task campaigns inline the common submission schema; new confirmation
  service launches retain pre-scoring execution/output bindings for independent
  assessment. Existing frozen campaigns and already-running services are unchanged.
- Correct future ARC task-artifact export to its supported generic template;
  preserve the current run's unsupported-CVPR-template failure without rerunning
  scientific work or changing the main SciTaste paper's target conference.

## 2026-10-01 — staged graph research and evidence anchors

- Acquired three attributed real graph contexts as one authored research task;
  preserved official masks, hidden supervision, source versions and rights limits.
- Added discovery export, source/selection freeze before target release, strict
  classification endpoints and joint one-packet primary/control confirmation.
- Executed twelve fixed reference procedures once; retained convergence warnings,
  prediction provenance and separate fitted/training-free-inference accounting.
- Constructed numeric/scope anchors from public validation and assessed an isolated
  session judge; this is neither a formal system comparison nor paper-judge validation.
- Updated bounded project progress and the next actual-framework delivery priority.

## 2026-10-01 — authored complete-research task data

- Materialized two real-data research tasks with attributed source bytes, independent
  recipe/date partitions, task questions, public claim/review protocols and private labels.
- Executed each fixed reference CLI once and retained environment/source/run bindings;
  reference feasibility is separate from autonomous framework and scientific results.
- Added integrity-bound public export, strict prediction coverage/group-weighted scoring,
  validation-only review evidence and fixed-denominator claim judgment accounting.
- Registered candidate status and explicit public-source contamination/coverage limits;
  independent AI task review does not masquerade as human gold or formal admission.

## 2026-10-01 — complete-research delivery recovery

- Added budget-inheriting session continuation of terminal Native workspaces, rejecting
  uncommitted actions and unresolved responses rather than replaying experiments.
- Route invalid scientific updates to one retained model correction; hypothesis identity
  and source integrity rules remain enforced before controller/tool execution.
- Fixed retained assessment request loading with computed-fingerprint verification;
  made pending scoring an explicit exit 75 and sealed assessment recovery resumable.
- Collected original failure-inclusive SCSL results and independently assessed ARC's
  revised manuscript. Recovery stays outside the original comparison's scores.
- Completed Native report recovery without experiment replay and imported its real
  figure into Markdown/TeX/PDF. Include scripts/ in bound report evidence.
- Separate session byte admission from provider token limits for internal review;
  preserve rejected legacy receipts when importing unchanged bounded advisory feedback.
- Bound paper-cycle continuation attempts, retain their original failure bindings,
  and reuse identical fingerprint-bound independent assessments without new generation.

## 2026-09-30 — benchmark-bound complete-research comparison

- Added official open-brief Native provisioning without preauthoring the research
  hypothesis; froze a real Native/AutoResearchClaw MLR-Bench assignment and rubric.
- Removed the ARC launcher's implicit 90-minute default; bound explicit comparison
  budgets and task identity, retaining upstream control and configuration limits.
- Added failure-inclusive collection, terminal-only text-rubric assessment and
  project progress publication. Scores remain absent until actually assessed.
- Kept external development evidence separate from the unfinished SciTasteBench
  primary population, mechanism ablations and claims of method superiority.

## 2026-09-30 — evidence-guided scientific reasoning in the Native loop

- Added bounded competing explanations, falsifiable probe predictions, diagnostic
  and inconclusive continuations, source-bound updates and explicit archival.
- Wired scientific design into task instructions, current execution state, action
  proposals, controller/Taste context, decision traces and successor-state handoff.
- Preserved old optional schemas and completeness-first delivery; no extra routine
  model call, unmeasured information-gain score or automatic scientific endorsement.
- Fixed a design/campaign-binding import cycle exposed by direct planning-node use.
- Recorded actual AutoResearchClaw wall-limit termination, successful subprocesses,
  non-comparable endpoint summaries and rollback-aware continuation requirements.

## 2026-09-30 — actual upstream framework with session model calls

- Added exact-request loopback chat transport: subagents answer model calls only,
  with no provider fallback, fabricated usage or replacement framework planner.
- Added a clean pinned AutoResearchClaw stage-1 entry point, native 23-stage flow,
  real CPU sandbox execution and outer filesystem/GPU/credential isolation.
- Retained two pre-model launcher failures and began the native real-data Wine
  development task; this is not a new formal SciTasteBench result.
- Native stages 1–3 completed with four actual model requests. Isolated missing
  arXiv dependencies and resumed native stage 4 with copied artifact hashes and
  remaining budgets; restored the original shared-environment requests version.
- Added factual native-progress publication and acquired actual pinned MLR-Agent
  code. Its native coding CLI remains a real integration requirement, not a
  permitted subagent impersonation.

## 2026-09-30 — full-task SciTasteBench main experiment

- Repositioned the manuscript and main plan around real research-framework
  comparisons on SciTasteBench; internal variants and action forks stay secondary.
- Added complete-task/source/framework/outcome contracts and a public-manifest
  CLI, with evidence separation and no imputation of missing results or usage.
- Separated objective experimental scoring from complete paper/revision delivery,
  and reusable framework provenance from scientific-task independence.
- Inventoried ten source collections/task families and five external frameworks;
  admitted no new formal tasks and retained unavailable adapters as unavailable.
- Used three inherited-session subagents for scientific design review, contract
  implementation and source inventory; no new supplier API or GPU calls.

## 2026-09-30 — cross-task research comparison

- Started a frozen cross-domain few-shot classification comparison using real
  ResearchAgent and Native Base, session transport and remote GPU execution.
- Extended evidence collection to single-candidate ML runs, validating the bound
  execution bundle and retaining historical-baseline semantics.
- Fixed Native meta-learning execution to honor the explicitly selected GPU.
- Aligned session proposal schemas with single/batch controller configuration;
  retained the pre-experiment schema failure and explicitly registered recovery.
- Added read-only collection of hash-verified original domain/way/shot scores,
  without rerunning evaluations or changing the primary metric.
- Following an actual first-convolution CUDA failure, recorded a symmetric
  CuDNN-disabled ingestion policy and unchanged-candidate recovery within the
  remaining measured time budget. Original failure and intervention are retained.
- Recovery produced 170/1000 predictions before exit 137, without a score. Deferred
  Native under host CPU saturation and synchronized the incomplete comparison.
- Corrected aggregate CPU limits for four-thread execution and added child CPU
  versus wall-timeout receipts. The original kill attribution remains unproven;
  no further GPU execution or empty scientific paper was generated.

## 2026-09-30 — automatic verified research handoff

- Added publication of completed ML research package facts to bounded project
  summaries without model calls, experiments or PDF regeneration.
- Delivery can opt into project synchronization; the recovery command can publish
  an existing report. Idea notes are preserved; concurrent edits and artifact drift
  reject publication. Unchanged publication is idempotent.
- Synchronized the completed matched-control follow-up, keeping measured stopping
  separate from an unperformed method revision and internal samples from agent runs.

## 2026-09-29 — metric-specific replication and scientific feedback

- Distinguished ten unlearning model samples required by the public development
  estimator from repeated complete research-agent trajectories.
- Registered a two-evaluation matched-control/feedback-revision package with a
  feasible bounded update schedule and measured-runtime-informed limits.
- Full-research collection now supports explicitly declared single-system follow-up
  packages and hash-bound public protocol/prior-review context; these are never
  relabeled as a fresh external comparison.
- Completed one ten-model control evaluation and model-backed stopping decision;
  retained the unused second slot rather than forcing a runtime-risky revision.
  Independent review and revised report delivery distinguish the coupled development
  metric from privacy guarantees and stopping from method improvement.

## 2026-09-29 — real external framework on a substantive ML task

- Added API-free session transport to both existing iterative ML research runners;
  actual upstream ResearchAgent planning and parsing remain unchanged.
- Added shared task-file, remote GPU selection and serialized experiment launch
  support, with per-attempt immutable candidates and retained cost accounting.
- Added full-research collection of every attempt and scientific metric components
  for the common report/review/revision workflow; no internal ablation is relabeled
  as an independent external method.
- Freeze executed candidate sources against reservation hashes and bind collected
  process/score/replica receipts into report inputs. Runtime amendments are retained
  alongside results rather than hidden as scientific method improvements.
- Future failed remote runs return bounded candidate-worker traceback tails. Shared
  GPU launch ownership remains reserved across unknown remote outcomes.
- Executed the same MLRC unlearning task with both real controllers. Retained the
  external complete score, Native timeout and both initial runtime failures; delivered
  independent-review-driven report revision and registered Markdown/TeX/PDF. No
  scientific-feedback method revision, applied Taste benefit or formal readiness claimed.

## 2026-09-29 — subagent research and same-instance artifact delivery

- Added session-backed report, independent review and revision without provider calls.
- Aggregation now retains tool traces and separates session responses/unknown token
  usage from actual provider accounting.
- Session proposal validation receives the same bounded format feedback as provider
  execution. A one-successor, zero-query session continuation preserves prior failure,
  exact task/Taste bindings and remaining request budget; no scored replay is allowed.
- Added hash-bound Markdown/TeX/PDF report delivery and project registration without
  changing the selected main paper or claiming scientific approval.

## 2026-09-29 — isolated analysis and source-grounded research package

- Added bounded scientific Python runtime mounting for shared Newton tools; code
  analysis is accounted separately from environment queries.
- Added live source qualification/abstraction, independent provider reviews and
  multiple reviewed-source bindings in the frozen Taste library.
- Completed six new development arms with prospective common terminal delivery;
  retained no-submission, abstention, format failure and incorrect-score outcomes.
- Added immutable report/review/revision synthesis and unique schema-checked proposal
  delimiter recovery without new model calls or scientific answer edits.

## 2026-09-29 — stateless provider research and concurrent decision freshness

- Added DeepSeek/GLM shared-tool execution with provider usage and bounded liability;
  raw calls, failures and terminal-only recovery remain separately recorded.
- Opt-in fresh Taste decisions tolerate unrelated run metadata changes while preserving
  project-intent/own-run invalidation, including edits later restored. Resume stays strict.
- Deterministic experience compilation and explicit unqueried recovery retain source
  bindings and budgets; final-answer normalization does not invent alternative science.
- Completed a six-arm hard-task development package: original valid submissions 0/6;
  five supplementary recoveries scored, all incorrect. No effect or formal readiness claim.

## 2026-09-29 — complete reviewed-experience comparison package

- Completed source-bound independent AI review and admitted one reviewed experience.
- Ran and scored all six planned external/Native/reviewed-Taste development arms.
- Added frozen campaign aggregation with result hashes, matched-contract checks,
  query counts, accepted applicability and rejected-deliberation distinctions.
- Retained operator-assisted external format failures and three concurrent revision
  rejections; no scientific superiority, cost equivalence or formal evidence claim.
- Published package analysis and next delivery scope; no Qwen API or GPU execution.

## 2026-09-29 — session source qualification and grounded abstraction

- Recorded the user's no-Qwen-API constraint in repository coordination rules.
- Added session source-quality/grounded-abstraction execution from retained source
  bytes, with profile/source-context binding and immutable runtime receipts.
- Added explicit development-only session qualification support; default verification
  retains its local/remote generation requirement and compiled provenance discloses
  session authorship. No session output is relabeled provider-attested or human.
- Real source-quality and grounded-abstraction invocations completed; independent
  review/library admission remain pending. Integration failures are retained, not
  overwritten. No provider API/GPU calls or full-suite run.

## 2026-09-28 — bounded living project documents

- Added a shared project summary contract and two working documents per phase;
  new projects receive the scaffold, while existing evidence remains untouched.
- Changed publications preserve prior summaries in one hash-addressed archive;
  project-local evidence references retain publication-time hashes.
- Bound current summaries into the project-progress model and research-plan panel,
  including Excluded study's actual imported work. No scientific execution authority inferred.
- One bounded create/publish/archive/UI-projection check passed; no full-suite run.

## 2026-09-28 — Excluded study CVPR project import

- Registered the existing Excluded study CVPR workspace as its own project with an imported
  paper bundle, revision documents and nine experiment-record navigation entries.
- Original working files and remote jobs remain untouched; imported observations
  are snapshots, not live monitoring or new SciTaste scientific evidence. Global
  latest-paper selection is unchanged. No Generation as Content code was modified.

## 2026-09-28 — reviewed Taste enters shared Newton execution

- Added accepted-set/source-quality/profile inputs to the Native session runner;
  reuses the verified library compiler, not arbitrary recalled text or raw JSONL.
- Freezes the compiled library and profile before execution and binds their hashes
  into the run contract. Existing deliberation selects transfer or intrinsic fallback.
- Both future Native conditions allow at most 32 session requests, preserving the
  same query/turn limits; prior experiment contracts are unchanged.
- One no-execution check compiled an existing reviewed chain and rejected incomplete
  treatment arguments. It did not deploy the unrelated source or establish Newton
  effectiveness. No full-suite test or repeated research task was run.

## 2026-09-27 — shared Newton research tools and external session execution

- Added a session transport for the pinned upstream MLAgentBench ResearchAgent;
  its research policy remains upstream code, with a disclosed Newton tool adaptation.
- Added shared batched experiment/final-submission tools for external and Native
  execution. Native charges actual queries, keeps raw observations distinct from
  scientific outcomes, and records controller abstention without a fabricated law.
- Separated final-submission freezing from judge requests. Session token usage and
  model cost remain unknown; bounded calls/queries are not matched token budgets.
- Completed external and Native no-Taste development arms: both recovered the law,
  using 18 and 12 queries respectively. This consumed development family is not
  a formal system comparison or an idea-to-paper evaluation. Applicable reviewed
  Taste is a separate prerequisite, not substituted with unrelated unlearning cases.

## 2026-09-27 — Native cycle operational-state propagation

- Added source-bound progress events for Native stage boundaries/model waits/delivery
  and a `project progress` CLI, independent of historical scientific-plan projections.
- Fresh next-planning requests consume frozen operational context; session resumes
  do not bind to changing status files or alter older pending model requests.
- Reconciled retained V4 delivery after checking its registered result and contract;
  no experiment or API invocation was repeated. One focused event-integrity check
  passed; a fresh complete cycle through these new hooks has not yet been run.

## 2026-09-27 — drawer navigation, project gallery and reconciled milestone

- Moved brand, language, project controls and evidence tools into the left drawer.
- Added descriptive project cards and a first-position new-project form backed by
  authenticated, metadata-only, no-overwrite ProjectRuntime creation.
- Reconciled the self-development core-delivery milestone at revision 1341 without
  changing its older scientific plan or claiming new experiment completion.
- One focused create/reject/conflict HTTP test passed; no full-suite or model call.

## 2026-09-27 — scientific-plan desktop and usable question entry

- Replaced the crowded default home with a clickable scientific timeline, selected
  phase and six workspace icons; evidence details and actions remain accessible.
- Phase adjustment has an explicit exit back to ordinary questions. Future-phase
  prompts no longer silently name the currently executable stage.
- Bounded large-project blocker/paper intent targets with declared original counts;
  optional cache metadata no longer delays enabling the composer.
- Actual browser navigation worked. A revision attempt failed at the model provider;
  no accepted planning change or experiment is claimed.
- An ordinary question created a deterministic workspace (HTTP 201); it took 112 s
  on this large project. The provider failure was HTTP 429, not successful generation.

## 2026-09-27 — restore the live self-development project home

- Project-only deep links now resolve to the default progress page.
- The progress composer selects the latest run with the canonical ICLR evidence
  program path; unrelated runs carrying that projection tag remain ordinary runs.
- Accepted the registered independent-review phase vocabulary and bounded resource
  requirement labels, including mixed-case task names.
- For repeated verified ARIES population revisions, the home shows the latest
  registration; older revisions remain accessible through the run explorer.
- The real self-development progress endpoint returned HTTP 200 after these
  changes. No scientific output or registered project record was modified.

## 2026-09-27 — connect published UI intervention to Native planning

- Planning consumes verified published user intent and requires a hash-bound
  addressed/deferred/conflict response; unresolved changes cannot select execution.
- Fresh cycle/direct Native launch refuses superseded or unaware plans without
  disrupting pending runs or completed artifact delivery.
- Existing program UI displays verified Native planning disposition and reason,
  distinct from deterministic overlay consumption or actual execution success.
- Five focused tests passed; no full-suite rerun, visual inspection, API or GPU call.

## 2026-09-27 — retained-source report delivery and explicit format recovery

- A real inherited-state objective run finished four actions, including grounded
  uncertain interpretation, report and explanatory figure definition. It used zero
  experiments/API calls; follow-on delivery exposed two integration defects.
- Retained reports can now use successful Read observations without fictitious code
  execution. Report-only preparation recovers its same empty reserved destination;
  failed workspaces and the original execution remain preserved.
- Added explicit source-bound FigureContract format repair, retaining the original
  model output and repair authorship. Claims cannot be retargeted by that repair.
- Continuation validation counts only current-segment decisions while retaining
  predecessor histories; final cumulative accounting includes terminal model waits.

## 2026-09-27 — preserve project budgets and legacy scientific records

- Retain project ceilings separately from run allocations; subsequent runs can use
  the original remaining budget rather than inheriting an exhausted allocation.
- Preserve canonical conceptual claims/unlinked evidence outside stricter typed
  assessment; record partial coverage and preserve incompletely assessed status.
- Task recompilation retains explicit experiment caps. Targeted construction checks
  covered consecutive allocations and unrelated conceptual-claim compatibility.

## 2026-09-27 — optional figure-contract delivery to Native papers

- Native seals optional explanatory FigureContract output and terminal canonical
  state. Report delivery renders SVG/draw.io, retains critic/patch records and creates
  a PDF asset using optional CairoSVG, with no model or experiment call.
- Paper import validates the same execution and artifact bindings before adding the
  conceptual figure. Historical reports and existing paper versions are preserved.
- One focused fixture passed: actual exports, idempotent reuse and caption-drift
  rejection. No visual inspection or conference-quality claim was performed.

## 2026-09-27 — recovered real inherited-state interpretation

- Actual Native execution inherited the existing project idea state and performed
  one declared-file read with a zero-experiment cap. An exact source quote exposed
  an extra JSON-escaping comparison defect; matching now uses observation text.
- Added deterministic recovery of consumed session interpretations into a separate
  source-bound canonical state, without rewriting original terminal status or
  replaying any model/tool. Actual recovered evidence stays uncertain and its new
  claim unsupported; reproduction advice does not authorize another experiment.
- Workspace preparation supports an explicit nonnegative experiment allocation;
  remote allocation mismatches reject. No new training or API call was used.

## 2026-09-27 — Native result-to-evidence interpretation bridge

- Optional interpretation content shares the existing proposal response; no extra
  provider call. Explicit committed source IDs, exact quotes and source-only metrics
  feed existing InterpretationCritic/EvidenceLoop on an atomic canonical-state copy.
- Unsupported new claims, uncertain measurement provenance, and conflicting replay
  remain guarded. No tool-success-to-claim shortcut, resource recharge or auto-launch.
- Hash-bound terminal scientific state enters next planning. Synthetic construction
  validated primary guards; real session interpretation remains unverified.

## 2026-09-27 — canonical state intake for Native research

- Added optional source-bound predecessor intake through installed CLI, planning
  and Native execution. Scientific context reaches proposal generation; hypotheses,
  contradictory evidence, claims and historical decisions are retained.
- Preserve cumulative usage and reject run allocations exceeding remaining budgets.
  Known-session checkpoint checks distinguish inherited from local decisions.
- Targeted construction verified contradiction retention, parent immutability,
  cumulative budgets and excess-allocation rejection. No new experiment was run.

## 2026-09-27 — initial objective acquisition integration

- Project CLI forwards initial acquisition options into the planning contract.
  Accepted selections can be explicitly materialized/resumed without another model
  call; network enablement stays separate and the existing 10 GB cap remains.
- Intake distinguishes acquisition waits from non-executable scientific plans and
  returns the prepared workspace-resource locator/hash for fresh planning. No study
  is implicitly launched, even when execution was enabled on the initial command.
- Actual retained-resource reuse verified disabled/enabled paths without downloads,
  provider calls or experiments. Fresh wrapper-driven acquisition is not claimed.

## 2026-09-27 — actual paper wait recovery and discovery session configuration

- Real review wait/resume uncovered computed nested fingerprints rejected by the
  strict facade schema. Check and remove only computed input fields on loading old
  packets; new packets omit them. Historical requests remain unchanged.
- Actual session-paper-resume-v1 recovered both review and revision waits and built
  a revised PDF, without rerunning an experiment. Paper coordinator exposes a
  configurable session wait duration (default unchanged at 600 seconds).
- Discovery semantic configuration accepts session identities and correctly reads
  local model identities. No-call construction verified; no discovery efficacy claim.

## 2026-09-27 — propagate paper session waits to the project entry

- Paper coordination retains a pending-stage pointer; Native report lifecycle
  preserves exit 75 instead of converting a model wait to a generic exception.
- Project research-cycle exposes the retained paper review/revision wait with
  completed execution status and no experiment relaunch requirement. Other errors
  still fail visibly. Same-command resume continues to verify original contracts.
- This closes a status propagation defect; arbitrary subprocess crash recovery
  and a real interrupted paper subprocess remain outside demonstrated evidence.

## 2026-09-27 — delivered Taste-informed functional cycle

- Completed session-functional-cycle-v2 using actual Native CPU tools and
  session-authored model replies: analysis, two figures, paper review/revision,
  experience disposition and accepted Taste-informed next planning. No new training
  or API calls; no scientific success or policy improvement is implied.
- Fixed fresh adaptive-policy state sealing: explicitly carry the default fields
  included in its hash while preserving historical omitted-field compatibility.
  Fifteen focused repair/entry/selection tests pass. The broad test attempt remains
  interrupted with unresolved failures, not a clean final integration gate.

## 2026-09-27 — Taste-informed planning and functional validation selection

- Replaced the unconditional completeness-first execution ban with a typed,
  gap-bound single Native validation route; no positive result or execution authority
  is implied. Updated stale capability descriptions and separated current gaps from
  immutable historical gap records.
- Initial and next planning now forward library/profile bindings and consult the
  existing grounded Taste deliberation node before design. Session pending pointers
  can advance from consultation to planning while preserving each wait.
- Actual session-taste-planning-v1 accepted a source-bound abstention and a bounded
  validation design, then compiled its selected task. A discovered generic task-name
  registration collision was fixed and preparation recovered without model recall.
- Compiler receipts now locate project-owned task identities; old receipt locations
  remain supported. Three selected-plan/entry checks passed; no full-suite repetition.

## 2026-09-27 — objective-to-Native-cycle entry

- Existing research-cycle CLI accepts an objective and declared task/resource
  options, preserving the prepared-plan route. Initial planning and provisioning
  feed the exact selected compiler receipt into the existing lifecycle.
- Added immutable intake/source binding and session resume receipts. Workflow-only
  decisions and rejected plans never silently select a substitute experiment.
- Actual session-objective-entry-v1 resumed an accepted workflow-only response and
  started no experiment. Positive task forwarding fixtures await the final gate.

## 2026-09-27 — resume Native session waits without replaying tools

- Added source/plan/treatment/workspace-bound checkpoints for known model waits.
  A process lock and committed state/trajectory checks reject ambiguous tool replay.
- Native reuses its sampling plan, frozen library and completed Taste receipts;
  pending Taste requests retain their original runtime intent.
- Project cycles expose pending execution and bounded per-request resume receipts.
- Actual session-native-resume-drill-v1 crossed four waits, read one declared file
  exactly once, then stopped. Four session responses, zero API calls, no new study.
  This does not cover arbitrary process death mid-tool or prove unattended research.

## 2026-09-27 — preserve pending paper-node session calls

- SessionResponsePending no longer becomes a terminal failed model-node ledger entry.
  The original runtime intent can resume without a fabricated charge or response.
- Review stores its facade request; revision retains its paragraph/evidence packet.
  Both lock the stage, validate retained contracts and return explicit pending exit 75.
- The paper coordinator resumes bounded exact-command attempts while preserving all
  initial receipts. It reports pending work instead of claiming a complete paper flow.
- Focused runtime wait→reply→resume test passed; no API or experiment execution.
  Native checkpoint and live paper-subprocess interruption coverage remain incomplete.

## 2026-09-27 — resume pending session planning at project entry

- Pending planning no longer falls through to a missing RESULT or unconditional
  existing-directory rejection. The project entry records a pending workflow status.
- Resume requires the original command, exchange and request fingerprint, and uses
  distinct bounded process-attempt receipts rather than overwriting prior exits.
- A planner lock prevents simultaneous consumers while its original input/contract
  validation remains active. Completed plans cannot enter the pending-resume route.
- One focused no-call recovery-policy test passed; no model call or experiment rerun.

## 2026-09-27 — session-assisted Native and paper lifecycle

- Added bounded Native session proposal/preference adapters and a distinct runtime
  session mode. Taste deliberation accepts session provenance without granting general
  memory admission or treating session outputs as provider/human review evidence.
- Native retained-report handoff preserves session identity instead of borrowing the
  task's API configuration identity; no report regeneration or experiment replay.
- Added session support to paper review, revision, paper flow and project-cycle CLI.
  Explicit retained paper flows can be reused after source/feedback validation.
- Real session-integrated-cycle-v1 completed analysis of retained remote observations,
  two figures, critical review, revised PDF, four abstentions and accepted next planning.
  Four Native actions, 14 total session responses, zero API calls/new GPU jobs.
- Interrupted waits/rejected responses remain an unfinished recovery boundary; no
  claim of uninterrupted general autonomy, learned benefit or paper readiness.

## 2026-09-27 — session-authored research planning

- Added a structured session exchange backend with fingerprint-bound request/reply
  artifacts and explicit pending behavior; replies pass existing node validators.
- Research planning supports --session-exchange without API enablement or credentials.
  Exact input continuation is allowed; existing terminal results are not overwritten.
- Actual session-core-planning-v1 accepted a session-authored plan based on registered
  idea and retained paper feedback. Zero API calls; session cost/tokens remain unknown.
- Added optional response provenance distinguishing conservative admission byte bounds
  and zero incremental API cost from unmeasured session usage. Other nodes are pending.

## 2026-09-27 — core completion scope freeze

- Established a fixed eight-hour functional delivery target, separating integrated
  Taste workflow completion from scientific efficacy and paper quality.
- Fixed installed research-cycle CLI dropping next-acquisition options and explicit
  acquisition/network flags when forwarding to the existing module entry.
- Session-authored response support is planned, not yet claimed implemented.

## 2026-09-27 — resume resource materialization without replanning

- Added resource materialize-planned-resources, binding accepted design/result and
  original options before resuming resource preparation. Model calls are not repeated.
- Plans publish acquisition handoff before doing resource work; outcomes are retained
  separately and prepared resources receive a distinct terminal receipt.
- Native cycles now surface pending resource work separately from accepted planning.
  Append-only status history and atomic current status preserve earlier snapshots.
- Reused model-acquisition-handoff-v1 successfully through this path with zero calls,
  downloads or experiments; interrupted-network behavior remains unproven.

## 2026-09-27 — model-selected resource acquisition handoff

- Research design can select exact licensed item IDs from declared acquisition
  options, mutually exclusive with experiment provisioning. Source constraints,
  templates and limits remain outside model authority.
- Planner --acquire-selection connects selection to the resource scheduler; network
  remains separately disabled by default. Native cycles accept next-acquisition
  options and optional handoff, without granting experimental execution.
- Real model-acquisition-handoff-v1 selected one retained public configuration and
  prepared a registered resource bundle: one call, USD 0.174564, no download/workload.

## 2026-09-27 — bounded resource acquisition scheduling

- Added resource acquire-workspace-resources, composing the existing acquisition
  engine and Native asset handoff. Existing receipts skip network; missing resources
  require explicit network enablement and a request ceiling within 10 GB.
- Immutable inputs, process lock, retained attempt outcomes and three-attempt bound
  preserve failures without automatic download loops. Cached handoffs verify source
  bytes before reuse. No ingestion or experiment authorization is granted.
- Real retained-receipt path completed and registered acquisition-workspace-cycle-v1;
  no new download, API call or experiment. New network scheduling path not live-tested.

## 2026-09-27 — acquisition receipts feed Native workspace resources

- Added resource prepare-acquired-assets: select retained acquisition item IDs and
  generate canonical asset manifests plus an optional model-selectable resource
  bundle, preserving pinned origin, license scope, hashes and explicit constraints.
- Existing download receipts remain download-only. No unpacking, ingestion, task
  execution or formal selection is authorized by preparation. No implicit downloads.
- Actual retained InnovatorBench configuration reference handoff registered under
  acquired-metadata-workspace-handoff-v1, with zero API/download/experiment activity.

## 2026-09-27 — ledger-visible review format recovery

- Review format retries now enter the normal runtime facade as distinct invocations;
  every rejected/accepted attempt retains its own cost and provenance. Same paper,
  evidence, profile and USD 2 ceiling; at most two calls, no verdict-driven retries.
- Report import uses the accepted invocation identity. Unknown/runtime-policy errors
  and unresolved provider reservations remain terminal, not silently replayed.
- One scripted-runtime fixture passed, verifying both retained entries and summed
  charges. No live API/GPU call or full-suite run.

## 2026-09-27 — shared format-only recovery for direct lifecycle nodes

- Planning and manuscript revision now share a one-retry structured-output boundary
  retaining original responses and per-attempt decisions under one provider ledger.
- Syntax/schema and specific identifier mistakes can be corrected; semantic
  rejection, negative findings, unknown errors and unresolved requests cannot trigger
  retries. Original USD ceilings remain; two total calls cover initial and child work.
- One focused no-call fixture passed. Runtime-facade review is intentionally not
  routed through this helper until multi-attempt runtime accounting is connected.

## 2026-09-27 — post-review planning recovered under project completeness priority

- Planning reads an optional project docs/WORKFLOW_GAPS.json registry when no
  explicit registry is supplied, binding its bytes and selecting completeness-first.
- One rejected-plan child may update only workflow-gap/priority/rejection-feedback
  fields; idea, objective, evidence, options and provider remain fixed. The provider
  ledger and USD 3 ceiling are inherited and duplicate/recursive retries rejected.
- Actual allocation v2 planning retry was accepted: structured-stage recovery, no
  experiment selection and no forced experience admission. Original rejection/status
  remain immutable; NEXT_PLAN_RECOVERY and WORKFLOW_STATUS_RECOVERY record recovery.
- V2 cumulative liability USD 3.326628 / 26 calls, no unresolved reservations.

## 2026-09-27 — recovered revision and completed live paper/experience flow

- Added one source-bound retry for duplicate/unknown revision paragraph IDs. Original
  rejection and provider ledger are retained; parent claims prevent duplicate retry,
  paper/review/evidence/provider are fixed, and the USD 3 revision ceiling is shared.
- Live retry produced the revised allocation PDF (146026 bytes); ten observations
  reached abstention disposition without fabricated credit. Experiments/review were
  not repeated. Post-paper planning ran but was rejected for an unknown workflow-gap
  ID; total v2 liability USD 3.076728 over 25 calls, none unresolved.
- Added separate workflow status so paper delivery cannot conceal a rejected next
  plan. Overall lifecycle completeness and review closure remain false.

## 2026-09-27 — actual allocation study and bound sibling-figure import

- Second live coordinator attempt completed 400 paired records, two figures and
  a report in 10 Native actions (413.60 seconds), including model repair of a
  plotting error. No score-driven rerun. Execution/report: USD 2.561352, 21 calls.
- Fixed the observed paper-import failure for ../figures inside a retained Native
  workspace: require recorded hashes, normalize only derived manuscript paths and
  retain original source artifacts. Existing traversal protection stays bounded
  to the owned workspace. Live import succeeded with two figures and no API call.
- Review completed; revision was rejected for duplicate/unknown paragraph targets.
  Total second-attempt liability USD 2.733780, 23 calls. No revised-paper/full-cycle
  completion claim; post-review planning has not yet run.

## 2026-09-27 — live unattended attempt and proposal-schema recovery

- The first unattended allocation cycle delivered report/review/revision/PDF and
  experience disposition, but execution stopped after four actions on a missing
  proposal rationale. Zero figures; no completed experiment claim. Total recorded
  execution/report/review/revision liability: USD 0.983268, 12 provider calls.
- Proposal schema validation now shares the existing one formatting-retry budget
  with JSON parsing. Exhausted proposal-format retries have a dedicated exception
  eligible for bounded continuation; unrelated validation errors are not retried.

## 2026-09-27 — recover interrupted experience collection automatically

- Native delivery and lineage disposition recover missing collection receipts from
  retained prospective captures without re-executing research or assigning credit.
- Partial attempts remain intact; publication is atomic and no-overwrite, with
  bound inputs and at most three attempts across invocations. Existing ambiguous
  collections still require diagnosis. One focused no-call fixture passed.

## 2026-09-27 — preserve execution progress across postprocessing exits

- Native orchestration can consume an ownership-bound execution receipt after a
  nonzero subprocess exit, continuing existing bounded recovery rather than
  relaunching experiments. Original exit codes and logs remain retained.
- Pending execution, budget, report and experience gates remain independent;
  persisted results do not certify scientific success or completed postprocessing.

## 2026-09-27 — bounded unattended Native continuation

- Added opt-in 0–3 automatic child continuations for recorded JSON interruptions
  and remote pending boundaries, using existing immutable recovery paths.
- Preserved budgets, task/treatment and ownership; stopped before report delivery
  when observations/requests remain unresolved. No low-score retry policy.
- One no-call policy fixture passed; no new API/GPU work.

## 2026-09-27 — explicit JSON mode for Native actions

- Added opt-in JSON-object response mode to the budgeted provider bridge and enabled
  it for Native proposals, preserving retry caps and structural/tool validation.
- A real replay of the retained malformed request returned a valid proposal batch;
  one call, no action execution or new experiment. Original failure evidence retained.

## 2026-09-27 — complete retained remote-case assets and disposition

- Added paired long-form replicate-summary figures; generated the remote case's
  second figure and separate PDF with no new experiments/model calls.
- Closed the interrupted capture as evidence-preserving exclusion after binding its
  original lock and recovered terminal result; no synthetic attribution or admission.
- Preserved prior pending receipts and unreviewed status of the derived paper.

## 2026-09-27 — remote artifacts through revised paper delivery

- Added Native Fetch Remote inventory/collection without execution, with visible
  artifact errors and job identity in model history.
- Added hash-bound original-remote evidence import for terminal reporting, excluding
  separate local repair measurements from remote study results.
- Delivered the remote-capacity report, actual review/revision and PDF. Preserved
  model JSON failures and operator-repaired status; second figure/capture closure remain.

## 2026-09-27 — live model-driven remote training and retained recovery

- Ran a model-designed, Native-selected remote GPU classifier study; original job
  completed in 9.333 seconds. Scientific quality/efficacy not established.
- Fixed Native artifact-relative paths, restored a remote decision interrupted before
  result publication, and made history projection tolerate explicit recovery records.
- Preserved original missing-artifact requests, local CPU repair deviation and later
  JSON interruption. Recovered original remote outputs without retraining. Paper pending.

## 2026-09-27 — generic remote pending-boundary recovery

- Connected original-job observation and terminal cost reconciliation to Native
  workspace continuation; observation-only mode cannot create new remote requests.
- Preserved parent evidence and recorded unreconciled historical Taste capture.
- One focused fixture passed, without remote/API/GPU execution.

## 2026-09-27 — preserve remote jobs across Native continuation

- Copy completed remote ledgers into child runs and verify manifests/checkpoint costs.
- Retain original remote identities and cached-result budget semantics across runs.
- Missing/pending/uncommitted outcomes remain blocked from new execution; one fixture
  passed without additional remote/API/GPU use.

## 2026-09-27 — actual remote Native artifact flow

- Completed assistant-selected retained-data analysis on 4090-2 through Native's
  remote tool and action handler; collected summary JSON/CSV and logs.
- No new scientific experiments, model calls or GPU usage. Registered local receipt.
- Removed stale CPU-only proposer instruction for explicitly remote-bound plans;
  clarified reservation-count versus scientific-trial accounting.

## 2026-09-27 — Native remote execution tool

- Bound optional remote resources into project tasks and model-selected provisioning.
- Exposed selected `Run Remote` actions, artifact retrieval and cost accounting to the
  Native controller without model control over hosts or resource ceilings.
- Preserved cached results and pending reservations; generic continuation remains
  fail-closed. One mocked transport check passed; no real remote/GPU run yet.

## 2026-09-27 — generic remote workspace substrate

- Added explicit project-scoped SSH job submission, detached execution, observation
  and terminal artifact collection, independent of fixed task adapters.
- Bound inputs and result manifests; repeated submissions observe without relaunch.
- One local CPU worker check passed; no real remote deployment or GPU execution yet.

## 2026-09-27 — recorded unresolved-run recovery

- Extended iterative Native continuation to observe a final pending remote experiment,
  bind its reserved source/budget and attach terminal costs to the original action.
- Kept parent evidence unchanged and exclusive continuation-budget ownership.
- One focused fixture passed; no remote/GPU execution or Taste admission claim.

## 2026-09-27 — observation-only pending experiment continuation

- Added bounded waiting on the same experiment reservation and connected it to
  Native single/iterative unlearning tools, defaulting to 300 seconds.
- Retained observation failures/timeouts as pending, with append-only wait records;
  terminal outcomes continue under the original action without extra model calls.
- One simulated-clock fixture passed; no GPU experiment was repeated.

## 2026-09-27 — live resource-selected provisioning

- One accepted model selection compiled a loadable Native plan without a prepared task;
  no experiment rerun. Historical evidence retained locally.
- Future task identities include their planning run to avoid registry collisions;
  planning inventory reflects current package lifecycle/provisioning capabilities.

## 2026-09-27 — resource-to-study provisioning

- Added optional model-selected workspace provisioning to research-design v4.
- Compiled declared asset subsets into fresh Native plans with preserved constraints
  and resource bindings; connected post-paper next planning without auto-execution.
- One focused fixture passed; no new API/GPU use or effectiveness claim.

## 2026-09-27 — Native workspace Taste integration

- Connected optional development library/profile inputs through Native project cycles.
- Bound continuation treatment identity and shared API accounting; Native inspection
  tools skip unnecessary deliberation. Two focused no-call tests passed.
- No experiment rerun, positive-result requirement or new effectiveness claim.

## 2026-09-27 — evidence-bound artifact-only figure completion

- Added package entry for empirical-distribution figures from hash-bound delivered
  data, with explicit grouping/series specifications and separate paper versions.
- Completed the allocation task's second figure using retained paired outcomes;
  preserved original artifacts and marked the supplemented paper unreviewed.
- No API calls or experiments were performed.

## 2026-09-27 — fresh recovered project cycle reaches revised PDF

- Completed package-owned project-study execution through actual review/revision,
  PDF, planning feedback and conservative experience disposition.
- Preserved the initial infrastructure failure, shared costs and explicit extra
  recovery turns. Reported equal policy outcomes without retuning or score claims.
- One requested figure remains missing; scientific review remains open and the
  recovered lifecycle is not classified as uninterrupted autonomous success.

## 2026-09-27 — actual project-study execution recovery

- Real run exposed and fixed Bash default-workspace Path handling; retained all
  original failed observations and provider charges.
- Added explicit bounded extra-turn recovery and source-bound local background
  session resolution; no unknown/live session is silently restarted.
- Stopped offering incomplete background terminal controls in the foreground runtime.
- Included root Python sources and results/ artifacts in report delivery.
- Recovered the same allocation task: four simulation conditions ran, both methods
  tied, replicate results/report/one figure exist. Review/revision delivery pending;
  the task's second requested figure is not yet produced.

## 2026-09-27 — fresh project-owned simulation and report budget reserve

- Added a report-reserve field to new project workspace plans and enforced its
  execution-stage admission ceiling without resetting the shared provider ledger.
- Prepared and launched a non-redundant CPU allocation study from a real accepted
  model design through the package-owned project cycle outside repository cwd.
- Fixed study specification and scope distinguish experimental subject policies
  from Auto Research framework comparisons; null outcomes remain deliverable.

## 2026-09-27 — package-owned feedback-to-planning continuation

- Moved research planning into the package with explicit backend/credential/code-root
  configuration; compatibility script retains legacy adapter inventory behavior.
- Native cycle continuation now uses the package planner outside repository cwd.
- Completed a real review/disposition-informed planning call without repeating any
  execution or paper stage; selected a fresh non-redundant project-owned cycle next.

## 2026-09-27 — package-owned Native report/review/revision lifecycle

- Moved terminal report delivery, import, paper cycle, review, revision and review
  recovery into package modules; existing scripts forward to those entry points.
- Added explicit writing backend/profile/venue/credential arguments and optional
  checkout-free Native cycle invocation; legacy paths keep their workspace requirement.
- Fixed historical candidate locator recovery outside repository cwd while retaining
  original evidence; new collectors use absolute output paths.
- Real completed Native cycle resumed from `/tmp` without workspace or API/execution
  enablement. No experiment, report, review or revision was regenerated.

## 2026-09-27 — package-owned Native execution services

- Moved Native workspace runtime and experience collector into the package while
  retaining compatibility script entry points.
- Removed implicit imports of unrelated development runners; provider transport,
  ranking ledger and project progress support are package-owned.
- Runtime source hashes no longer depend on repository-relative paths. Credentials
  retain private-file validation, with explicit path/project-root lookup.
- Repository-external no-call import succeeded with all script imports blocked;
  no fresh experiment or full package build was performed.

## 2026-09-27 — project-owned study workspaces

- Added source-bound project asset manifests and selected-study workspace plans,
  exposed through the installed project preparation command.
- Native runtime now initializes project workspaces without importing a benchmark
  TaskRunner, while retaining existing benchmark compatibility and continuation.
- Connected the plan kind to task options, compilation and project cycle dispatch.
- Prepared and initialized an actual project-owned workspace without API calls,
  experiments, copying prior results or claiming an official benchmark run.

## 2026-09-27 — Native design-to-task compilation

- Extended prepared task options beyond unlearning to the Native workspace executor.
- Bound selected studies/comparison arms to immutable design files and original
  task resources; forwarded study instructions to execution and report generation.
- Clarified component-vs-broad-study planning and local hypothesis/comparison IDs.
- Real proposal v3 compiled and loaded without execution; v1/v2 rejections retained.

## 2026-09-27 — Native lineage experience disposition

- Shared conservative experience routing between measured and Native cycle paths.
- Native cycle follows source-bound continuation links, validates candidate/source
  identities and evidence, and records explicit abstention/rejection/pending states.
- Actual six-run lineage: twelve candidates routed as abstentions; no new calls,
  experiments or policy admission. Next planning receives disposition evidence.

## 2026-09-27 — project-level Native workspace cycle

- Extended the installed project research-cycle command with executor-specific
  dispatch and Native execution/report recovery locators; old unlearning defaults
  remain supported and incompatible options fail explicitly.
- Added project-owned locking, source-bound terminal summaries, experience-candidate
  validation and optional non-executing next-plan generation from paper feedback.
- Reused the real completed Native task through the product command without API or
  experiment enablement; no report/review/revision stage was repeated.
- Runtime script/config checkout remains an explicit dependency.

## 2026-09-27 — Native terminal report and review-feedback delivery

- Added a report-only terminal handoff that preserves Native workspace evidence,
  source lineage and the original shared API ceiling, without reopening experiments.
- Connected report import, actual review/revision/PDF and direct-cycle feedback for
  planning; the Native launcher optionally invokes the resumable lifecycle.
- Removed discarded alternatives from model history while retaining original
  trajectories, tool results/errors and retrieval references for excerpted reads.
- Real task delivered five-figure revised PDF despite equal method metrics;
  scientific review remains open and this is not formal benchmark acceptance.

## 2026-09-26 — completeness-first proposal format recovery

- Added one budget-accounted JSON format retry before Native tool dispatch,
  retaining the invalid response/hash without heuristically rewriting actions.
- Continued existing experimental outputs rather than requiring metric gains;
  original cost and execution limits remain shared across continuations.

## 2026-09-26 — Native workspace interruption recovery and experience collection

- Added explicit sibling continuation with retained state/history/workspace,
  inherited provider ledger/time and single-child budget ownership. Unresolved
  requests and background sessions cannot be blindly restarted.
- Fixed schema-echo proposal handling and instance-format prompting; reduced
  irrelevant source hashes and duplicated Write/Read source in model context.
- Open-tool experience can omit unavailable allocation context instead of inventing
  fixed experiment budgets. Eleven real action candidates were quarantined.
- Real run stopped before exceeding the USD 8 admission limit; 24 calls / USD 6.765108
  liability, no unresolved reservations. Report completion remains unfinished.
- Preserved a historical write-refusal misclassification and fixed future status
  mapping; no prior execution record was rewritten.

## 2026-09-26 — live Native CPU/API task launcher

- Prepared tasks now bind the controller owner; an upstream arm cannot silently
  become Native execution. Existing default plans remain compatible.
- Added an explicitly budgeted Native proposer/controller/tool runtime with durable
  provider accounting and existing prospective decision/outcome capture.
- Extended experience collection to optional all-action quarantine without changing
  its not-attributable credit, admission requirements or historical default filter.
- First real Native task is running; successful and failed tool observations retained.

## 2026-09-26 — Native control over external workspace tools

- Added a tool-only environment without instantiating an upstream autonomous agent.
- Extended the existing Native proposal/handler path with explicit tool/action
  mappings and argument-schema validation; optional tool parameters remain supported.
- Tool failures and wall-time costs are retained; arbitrary shell probes are not
  automatically counted as scientifically validated experiments or objective scores.
- One deterministic controller/decision-log fixture passed. Full live Native CPU/API
  launcher and scientific experience attribution are not yet exercised.

## 2026-09-26 — benchmark tool selection/outcome capture

- Added durable ordered pre-tool selections and post-tool feedback, source/event
  hashes, unresolved-call retention and explicit observation-only dispositions.
- Existing benchmark runner exposes prospective capture; project task entrypoint
  binds the mode and registers its terminal disposition. Completed-task resume
  preserves old executor provenance rather than requiring current source equality.
- Replayed 38 real historical choice/outcome pairs, all paired, without paid calls.
  Replay is explicitly non-prospective and grants no Taste admission or policy update.
- Consolidated the completeness plan's current status separately from superseded
  historical live/pending notes.

## 2026-09-26 — actual experiment report through review and revision

- Added content-bound import of the original benchmark report, preserving prose
  and six figures; relative figure links normalize into a self-contained bundle.
- Revision now carries registered figure assets and correct nested file locators.
- Prepared-task runner exposes direct report continuation, separately from drafting
  a new case study. No-call resume of the real completed path succeeded.
- Two calls completed review/revision (USD 0.353436 liability); revised PDF built,
  review still open, no additional experiment or project-current-paper replacement.

- Actual prepared CPU/API execution completed: 675.084 seconds, 39 LLM-call events,
  generated code, metrics, sweep, six figures and report; terminal delivery retained.
  Added content-bound terminal artifact manifest and project registration. Official
  scoring and independent metric validation were not performed.

## 2026-09-26 — project-bound CPU/API benchmark execution

- Added preparation/loading of real benchmark tasks with current-Idea, source,
  visible-data and API configuration bindings; existing official executor reused.
- Added persistent launch records, terminal-delivery resume and optional paper
  continuation without blind experiment retries. No hidden target data is provisioned.
- Declared ResearchHarness optional dependencies for Python 3.12. Actual development
  launch advanced past an archived missing-dependency failure into live execution.

## 2026-09-26 — review-informed completeness planning

- Planner consumes verified registered reviews and retained revision responses
  from completed paper flows, including explicit revision recovery histories.
- Added optional completeness-first priority with project-owned workflow gaps and
  a separate next implementation action. Deferred studies no longer appear as the
  immediate execution choice; unknown gaps or experiment selections are rejected.
- Product cycle forwards paper feedback and an optional frozen workflow-gap file.
- Two actual planning calls: first wrong-priority proposal retained/not adopted;
  corrected contract chose general task provisioning. USD 0.274740 liability, no GPU.

## 2026-09-26 — real benchmark paper flow and bounded revision recovery

- Ran retained benchmark observations through section drafting, real review and
  revised Markdown/TeX/PDF build without replacing the project current manuscript.
- Revision input separates protected headings from editable paragraph IDs while
  retaining backward-compatible application of earlier input packets.
- Measured lifecycle supports explicit terminal-rejection recovery to a new output,
  retaining old response, binding and cost; draft/review are reused, not rerun.
- Ten real calls including one rejected revision, USD 0.600804 conservative liability,
  no unresolved reservations or GPU work. Scientific review remains open.

## 2026-09-26 — benchmark terminal results into shared paper delivery

- Added project-local ResearchClawBench receipt/report/score binding and delivery
  import, preserving failed runs and absent scoring without manufacturing zeros.
- Shared paper preparation accepts benchmark observations without assuming a
  baseline comparator. Terminal runner optionally continues into registered paper
  drafting, review and revision; paper failure never requires experiment relaunch.
- Imported two historical real runs and prepared their writing input without paid
  calls. Fresh integrated execution and generated paper remain unexercised.

## 2026-09-26 — policy snapshot binding into development decisions

- Added current-Idea and complete-bundle loading for project policy refreshes.
- Product coordinator and Native runner accept explicit development-policy-refresh
  selection; policy/provenance are frozen and experiment/stop abstention is retained.
- One offline consumption of an actual retained decision abstained on insufficient
  support and uncertainty. No API/GPU work or project-default activation occurred.
  Live use of the new selection option remains unexercised.

## 2026-09-26 — admitted experience to fitted policy snapshot

- Extended the durable review launcher to outcome-blind decision-family review.
- Added a resumable command that imports actual family review ledgers, assigns the
  family, seals the project corpus and fits a separate non-activated policy snapshot.
  Optional prior-corpus accumulation verifies original admission/assignment hashes.
- Two real classification calls agreed on adaptive-allocation (USD 0.064788).
  Policy fitting and no-call resume succeeded; one episode supplies only 0.6 support
  against the unchanged minimum 3, so no operational activation is claimed.

## 2026-09-26 — real experience admission and producer identity binding

- Added source-draft identity recovery and pre-call exclusion of the attribution
  producer model; model-drafted attribution imports/admissions require producer IDs.
- New review invocations use run-specific IDs, allowing distinct runtime evidence.
- Materialized two producer-independent real model reviews and admitted the retained
  revised negative episode through the existing CLI. Two calls: USD 0.438432
  conservative liability. No policy update or GPU execution occurred.
- Retained earlier same-model review with an explicit ineligible disposition;
  preserved the GLM 429 failure and its unresolved accounting.

## 2026-09-26 — packaged research-cycle coordinator and product command

- Moved coordinator and artifact registration into `scitaste.project`, retaining
  compatible script imports/entrypoints.
- Added `scitaste project research-cycle --workspace CHECKOUT` with shared options,
  explicit executable workspace and caller-relative path handling.
- A real completed cycle resumed successfully from outside the checkout with
  API/GPU execution disabled. Remaining backend scripts still require a workspace;
  standalone wheel execution of the entire research stack is not established.

## 2026-09-26 — model-selected supported lifecycle completed

- Actual remote execution completed three attempts / 30 replicas and automatically
  continued through draft, review, revision, PDF, experience disposition and next
  planning. Three abstentions remain non-admitted; no policy update is claimed.
- Fixed continuation artifact registration reusing the parent run ID. Explicit
  artifact run IDs preserve legacy defaults; no-call/no-execution resume succeeded.
- Initial planning through continuation used 35 calls, USD 4.066656 conservative
  liability, no unresolved reservations. Broad autonomy and proposal quality remain
  unfinished; the next proposal is not adopted as an execution plan.

## 2026-09-26 — model selection compiles into the existing task lifecycle

- Planning accepts verified prepared-task options and a typed single-arm selection.
  It cannot alter resource/scorer/source bindings or impersonate a full campaign.
- Selected components automatically compile via existing project-task preparation,
  retaining exact design and task-template provenance.
- A real planning call selected and compiled a resource-bound development task.
  Its complete lifecycle is now launched; results remain pending.

## 2026-09-26 — project-bound remote execution resources

- Prepared unlearning plans can carry catalog-derived host identity, explicit
  bundle/code/Python paths and device selection instead of relying only on
  executor constants. Native and iterative experiment launches consume it.
- Transfers and execution use the frozen explicit SSH destination; legacy runs
  retain historical bindings. Credentials remain external and idle checks remain.
- One mocked route/observe test passed; the self-development project's
  `resource-bound-unlearning-study-v1` plan was prepared without API/GPU use.
  A live execution of this new binding remains outstanding.

## 2026-09-26 — generated-study registration and campaign entrypoint

- Added `run_generated_study_campaign` to connect compiled designs to project
  evaluation registration and the existing campaign runner, including activation,
  resume and explicit failed-assignment retry.
- Preserves separate implementation launcher/resource authority and immutable
  study bindings; observation receipts are retained without overwriting history.
- Import/CLI/Ruff checks only; no generated campaign executed and no API/GPU used.

## 2026-09-26 — completed-cycle feedback into subsequent planning

- Added source-bound previous-cycle planning context, retaining all failed and
  successful attempts and experience dispositions without automatic admission.
- Added optional post-delivery planning to the cycle coordinator, with separate
  cost ceiling, persistent start/result receipts and no automatic GPU execution.
- Exercised the direct feedback/planning path once on actual completed artifacts;
  retained the structurally accepted but scientifically flawed design without
  adopting it. The composed coordinator branch remains unexercised.

## 2026-09-26 — compiled campaign isolation and implementation contract

- Generated manifests now receive deterministic new identities and write targets
  under their own compilation directory, instead of inheriting a prior campaign's
  output/archive locations or echoing its protocol identity.
- Compiler retains implemented system refs, registered estimand/endpoint and model
  proposed comparisons separately. Actual recompile of the retained v3 selection
  succeeded without another model call or experiment; no semantic equivalence is
  asserted between learned-policy on/off and contrastive-experience/Raw RAG.

## 2026-09-26 — live planning-to-matrix compilation completed

- Separated explicit development split use from held-out Taste-training provenance.
  Planner and compiler share one eligibility rule; formal/unknown splits remain
  excluded and original isolation flags are preserved.
- Added the existing Native perception runner to the source-bound inventory.
- One real planning call generated and compiled a paired development matrix while
  retaining a separate external-framework study with missing integration. No GPU
  launch or inherited approval followed; scientific semantic alignment remains open.

## 2026-09-26 — model-selected registered development matrices

- Planning accepts pilot protocol options and can emit exact lane/task/system
  selections for automatic handoff to the existing matrix compiler, without launch.
- One real selection call was rejected for a protocol/executor ID mismatch and
  selection of a held-out-marked task. No assignment or experiment was created.
- Inputs now expose compiler-eligible task IDs separately from protocol and
  executor identities. Development versus formal holdout semantics remain a
  integration gap; no isolation flag was silently relabeled to obtain a passing run.

## 2026-09-26 — development design/task matrix compiler

- Added explicit task/system/lane selection from an existing pilot resource
  manifest into the existing prelaunch and cell-plan schemas, plus design binding.
- Preserves dataset/resource identities, resets inherited approval and claim scope,
  and excludes formal/held-out resampling. Requested metric and registered endpoint
  are retained separately; semantic equivalence is not silently asserted.
- Entry-point import/help and touched-file style checked; live compiled-campaign
  execution is not established by this addition.

## 2026-09-26 — research design integrated with existing campaign runner

- Added launch-config v1.2 with an exact project design/study and comparison-to-
  system mapping. Existing v1.0/v1.1 canonical identity rules remain unchanged.
- The existing campaign runner validates idea/plan binding, complete comparison
  mapping and matched task/seed/repetition coverage before dispatch. Existing
  resource, evidence and checkpoint mechanisms remain authoritative.
- Added a no-execution converter from a design plus existing campaign plan and
  launcher config. This does not generate task populations, scorers or missing
  external-framework implementations.

## 2026-09-26 — design-bound study-component execution configuration

- Project task preparation can bind an exact model design, study, comparison and
  treatment/comparator arm. Hypotheses, sampling, metrics, stopping and declared
  gaps remain in the task context and frozen plan instead of being reduced to a
  question string.
- Executor substitution and changed design bytes are refused. The binding is
  explicitly one component, not proof of a complete matched campaign or scorer.

## 2026-09-26 — source-bound planning capabilities and execution handoffs

- Replaced the planner's two-adapter view with seven explicit source-bound
  capabilities, including external benchmark arms, decision comparisons and result
  imports. Code existence is not advertised as verified execution readiness.
- Structurally accepted designs now emit per-study execution handoffs with source
  bindings, declared gaps and resource requirements, without executable commands
  or implicit experiment authorization.

## 2026-09-26 — model-backed scientific planning proposal

- Added project-idea-bound design proposals separating hypotheses, external-method
  comparisons, mechanism ablations, experimental paradigms and execution gaps.
- One real call produced a structurally valid but priority-inadequate design; it
  is retained without execution. Added requested comparison-role coverage so a
  future system-evaluation request cannot silently become an ablation-only plan.
- This is planning infrastructure, not proof of adequate autonomous study design.

## 2026-09-26 — retained advisory review recovery and completed prepared study

- Added narrowly scoped evidence-flag recovery: only experiment-action concerns
  with missing positive evidence flags may be normalized, with all other original
  node checks re-applied. Prose/verdict and rejected runtime status stay unchanged.
- Integrated recovery into fresh review and checkpoint resume; it performs no
  provider call and grants no experiment execution or scientific approval.
- The live idea-bound study resumed to revised PDF and three abstaining experience
  records without repeating GPU work or drafting. Whole-project completion and
  autonomous study design remain false.

## 2026-09-26 — prepared-study lifecycle coordinator

- Composed idea-bound Native execution, baseline-inclusive measured delivery,
  sectioned paper/review/revision and experience disposition behind one entrypoint.
- Frozen inputs and an exclusive launch marker prevent silent experiment restarts;
  interrupted work remains available for observation/reconciliation. Completed
  paper stages use their own resumable checkpoints.
- This initial coordinator supports the iterative unlearning adapter. Explicit
  study preparation is not autonomous experimental design or general task support.

## 2026-09-26 — project-idea binding at Native execution entry

- Added explicit plan preparation from a verified current project idea, a bounded
  study question, an existing task template and project-owned candidate sources.
- Native accepts `--project` and `--project-plan`, binds plan provenance into its
  execution contract and refuses continuation with a different plan. Existing
  launcher defaults remain compatible.
- Prepared the self-development unlearning plan without launching experiments.
  This connects scientific purpose to existing adapters; automatic study design
  and arbitrary-task execution are not established by this increment.

## 2026-09-26 — measured-cycle experience disposition

- Linked measured source, delivered outcomes, revised paper and exact collected
  experience candidates into a project-registered receipt, without additional calls.
- Observation-only unassigned credit can end in explicit abstention; directional
  claims require review and positive review still requires separate admission.
- Integrated disposition into the measured-paper coordinator when a collection
  exists. Original controller interruption, open review and unchanged policy remain
  explicit; this does not establish whole-project completion or successful learning.

## 2026-09-26 — section-resumable measured-paper composition

- Added a measured-delivery coordinator joining live drafting, candidate build,
  review and revision without launching experiments or requiring positive results.
- Added optional prose-per-section drafting to avoid a single malformed long JSON
  response discarding the manuscript. Each section binds its prompt and retained
  response; resume reuses saved responses and never blindly repeats a paid call.
- Candidate prose remains unapproved. The original malformed whole-paper response
  is preserved, and neither pathway establishes whole-project completion.

## 2026-09-26 — automatic initial candidate construction

- Combined retained-response recovery, ordinary manuscript compilation and project
  registration in an idempotent, locked command with source/artifact bindings.
- Exercised the real stored response without another API call. The candidate
  cycle can now invoke this initial build before its review/revision stages.
- Original runtime failures and semantic issues remain visible; neither current
  aliases nor publication-readiness flags are changed.

## 2026-09-26 — resumable candidate-paper cycle

- Added a contract-bound, locked review/revision/build coordinator that reuses
  matching imported reports and registered revisions. Durable start markers and
  existing outputs prevent blind retries after interruption; changed evidence
  rejects resume. Completion is explicitly scoped to this artifact segment.
- Adopted the real previously executed cycle without further calls, and aligned
  Markdown labels across original and revised manifests for subsequent cycles.

## 2026-09-26 — actual candidate review/revision/build handoff

- Added a bounded paragraph-revision node for unapproved papers. Edits bind source
  bytes, known paragraphs, concerns and supplied evidence; model responses cannot
  grant scientific approval, close review or execute experiments.
- Added a live revision command consuming registered review packets and reports,
  retaining proposal/cost/source evidence, building a separate manuscript and
  registering it without selecting it as current.
- One real revision produced Markdown/TeX/PDF. Known factual and stylistic issues
  remain explicitly recorded; completed artifact flow is not quality acceptance.

## 2026-09-26 — registered live review of a real lifecycle manuscript

- Added a one-call launcher using existing paper-review material, durable model
  runtime and report import. A rejection becomes revision_required, not a workflow
  failure or authority to launch experiments.
- Registered the independent preview without changing current-paper aliases and
  imported real Qwen feedback. The manuscript remains scientifically unapproved;
  candidate revision without a pre-existing argument contract is the next gap.

## 2026-09-26 — recover real drafting prose into a reviewable paper bundle

- Added bounded, unique extra-brace recovery that preserves prose and numbers,
  records original request/response hashes, and retains semantic failures.
- Fixed the paper-node prompt contract to explicitly supply its expected input
  fingerprint and clarify limitation paragraph metadata; filled context scopes.
- Compiled the recovered real case into Markdown/TeX/PDF through the ordinary
  renderer with an explicit unreviewed provenance label. Venue-submission gates
  remain unchanged, and no main-paper aliases were replaced.

## 2026-09-26 — live evidence-paper runtime integration

- Added a project-registered one-call drafting launcher with prepared-input and
  source-selection bindings, explicit generation limits and shared provider costs.
- Real execution exposed two pre-call integration defects (required context cost
  and backend output ceiling), now fixed. Two subsequent calls produced invalid
  JSON, including whitespace degeneration under JSON mode; neither was promoted
  to a paper. Raw responses and runtime failures remain available for recovery.

## 2026-09-26 — measured delivery to paper-node input

- Added a project-contained preparation command bridging measured experiment
  delivery to the existing evidence-grounded paper drafting model. A separate
  editorial brief cannot overwrite observations or limitations; numeric allowances
  come from measured values rather than hashes or run identifiers.
- Prepared a real negative-result case-study packet without changing the system
  manuscript. Draft generation, paper review and revision are not yet claimed.

## 2026-09-26 — completeness-first lifecycle priority

- Prioritize integrated live results → interpretation → paper → review/revision
  before optimizing scientific effect. Negative results and rejected experience
  remain valid lifecycle outputs, with no relaxation of evidence integrity.
- Completed the upstream development review-tool interface: optional code advice
  now uses the same implementation and provider budget as Native, is recorded
  in the contract, and cannot change on continuation. No new study was launched.

## 2026-09-26 — no-call delivery at an explicit experiment limit

- Native development exposes a contract-bound opt-in to stop before another
  model decision when its experimental allocation is consumed. The stop records
  resource ownership, preserves unresolved execution, and proceeds to delivery.
- Continuation cannot change this policy. Existing runs and default interactive
  behavior remain unchanged; no model decision or scientific success is invented.

## 2026-09-26 — explicit provider-budget terminal state

- Provider budget refusal now carries numeric admission diagnostics without
  prompts or credentials. Native and upstream development launchers distinguish
  it from unexpected interruption and still deliver completed measurements.
- The contextual development run delivered all three negative experiments and
  selected its original baseline. Its historical RuntimeError remains unchanged:
  the prior handler did not preserve enough detail to prove its exact cause.

## 2026-09-26 — review-guided experience attribution revision

- Attribution drafting accepts an optional retained critique bound to the exact
  candidate, request and raw response. The new prompt asks for evidence-preserving
  revision or abstention, not forced acceptance or automatic credit admission.
- Added `--revision-review` to the existing bounded drafting command. Each
  revision keeps the review digest in its contract and requires fresh review
  before any later admission; a single AI critique is not a completed panel.

## 2026-09-26 — distinguish Taste participation from recommendation adoption

- Development summaries and delivery reports now count agreement, disagreement
  and missing action bindings between non-abstaining Taste recommendations and
  final controller actions. These descriptive counts do not establish causality.
- The live contextual unlearning trajectory contains a genuine disagreement;
  reporting it does not change controller behavior or experimental assignments.

## 2026-09-26 — attribution draft to quarantined review candidate

- Added a verified bridge from a saved attribution-node result to a new episode
  candidate. Original observations, alternatives, selected action and evidence
  stay unchanged; proposed credit and boundaries remain unreviewed hypotheses.
- Checks include request/response fingerprints, original evidence bytes, raw
  provider response agreement and outcome/confounder references. Abstaining drafts
  do not create credited candidates. This does not independently attest provider
  execution, complete a review panel or authorize policy updates.
- Materialized one real v4 draft for the existing attribution-review interface;
  the original observation and draft artifacts remain immutable.

## 2026-09-26 — shared source-bound scientific task context

- Native and MLAgentBench development entrypoints accept the same optional
  `--task-context` package. Source hashes and exact excerpts are verified before
  bounded facts are added to the common research problem and frozen contract.
- Prepared sample-level unlearning statistics from candidate-visible retain/forget
  labels and public metric excerpts. No scoring examples or reference weights are
  exposed; operator-declared visibility is not claimed as automatic classification.
- Existing runs remain unchanged. The real context package passed source/excerpt
  binding without new API or GPU experiments.

## 2026-09-26 — automatic post-experiment experience collection

- Terminal experiment delivery now compiles prospective decision/outcome captures
  into quarantined experience candidates when a sampling plan exists. Attribution
  and review remain required; no policy update or causal credit is invented.
- Missing completion projections are explicitly listed as unresolved instead of
  crashing collection. Invalid present evidence still fails verification, and
  collection failure is reported separately without destroying valid delivery.
- The existing completed v2 trajectory yielded three real quarantined candidates
  through this path without new model calls or GPU execution.

## 2026-09-26 — reviewed Taste reaches executed Native decisions

- Live development v4 recorded non-abstaining, ledger-bound SalUn precedent use in
  code modification and experiment-launch decisions. Code modification completed
  and the remote experiment started; no scientific gain is yet established.
- This connects actual source screening, independent AI review, feedback revision,
  development-library compilation, applicability deliberation and tool execution.
  It is not formal evaluation, verified provider diversity or a full publication loop.

## 2026-09-26 — live Taste acceptance and preference-format interruption

- The corrected v3 run produced one accepted live Taste deliberation, then stopped
  before any GPU experiment when preference responses twice spelled rationale as
  rationate. The default preference parser now accepts this exact non-empty alias,
  retaining raw response bytes and all action/score validation. It does not invent
  absent reasoning or relax unrelated structured model schemas.
- Zero-experiment runs now produce an explicit no-experiment delivery record
  instead of crashing in result export. One focused alias regression passed.

## 2026-09-26 — treatment participation included in experiment handoff

- Automatic experiment reports now include observed Taste invocation outcomes,
  selected-precedent decisions, abstentions and fallback reasons from the terminal
  summary. This keeps failed integration distinct from an effective treatment when
  handing experimental evidence to writing, without promoting diagnostic runs to
  formal scientific results.

## 2026-09-26 — recorded online Taste participation in research summaries

- Native and iterative summaries now distinguish invocation outcomes, fallback
  reasons, controller traces, abstention and selected precedents. Enabled profiles
  alone and post-hoc repaired outputs never count as online Taste participation.
- Completed singleton support in persisted controller traces and extended the one
  focused regression through controller execution and decision serialization.
  Participation is not a claim of scientific improvement or formal validity.

## 2026-09-26 — complete singleton deliberation output support

- Live v2 exposed a remaining output-schema minimum of two assessments despite
  one-case input support. Applicability and deliberation outputs now accept one
  assessment; exact closed-pool coverage and transfer validation remain enforced.
- Extended the focused regression through input, proposal and semantic validation.
  Two saved real responses pass the corrected validator post hoc, but their original
  rejection receipts are unchanged and no effective online intervention is claimed.

## 2026-09-26 — observe-only recovery after local driver interruption

- Added `scripts.observe_native_unlearning` to collect an existing project-owned
  remote attempt from its binding without launching or resuming experiments.
- Remote collection now exposes observed process liveness and collected replica
  count, distinguishing a still-running process from missing terminal evidence.
  Existing immutable terminal receipts are not rewritten.

## 2026-09-26 — single-precedent live deliberation integration

- A live Native integration exposed a two-precedent minimum that silently skipped
  the one-case reviewed library. Allow one grounded precedent to be assessed while
  retaining at least two current actions and existing scientific transfer checks.
- Fallback records now retain the validation reason instead of only a generic
  no-pool label. The initial run was interrupted; its already launched remote
  attempt must be observed, not relaunched, and is not a Taste-effect result.

## 2026-09-26 — reviewed precedent to development library

- Added a source-quality and actual-review-chain verified compiler for original
  and revised grounded precedents, consumable by the existing Native retriever.
- Materialized one SalUn precedent from its accepted independent AI reviews,
  preserving EVIDENCE stage and conditional transfer boundaries. This is a
  development library, not human-validated data or evidence of Taste improvement.
- No new API/GPU call or full-suite run was needed for this handoff.

## 2026-09-26 — locked feedback drives source-preserving Taste revision

- Added a revision model node and command path that bind actual locked rejection
  findings to the unchanged screened source and previous candidate. Feedback is
  explicitly not scientific evidence; generated revisions require fresh review.
- Completed real SCRUB and SalUn revision calls (USD 0.383064 conservative API
  liability combined). SCRUB revision v1 received two further rejections for
  confusing unevaluated scope with observed failure; no library admission occurred.
- Removed arbitrary two-condition applicability/failure quotas and clarified the
  distinction between unknown transfer scope and demonstrated failure. One grounded
  boundary is sufficient; source quotation validation remains enforced.
- One focused regression passed for preventing review text from becoming source
  evidence. No full-suite rerun, GPU launch or formal scientific claim is implied.
- Fresh independent-context SalUn revision reviews agreed to accept and were
  locked/finalized; operational library admission remains separate. SCRUB revision
  v2 failed exact-quotation validation (one call, USD 0.177612), with no retry.
- Screening console output now separately reports quality and abstraction outcomes
  and explicit non-admission, so reused quality acceptance cannot hide a failed
  revision.

## 2026-09-26 — blind review handoff and source/abstraction separation

- Paper screening can automatically prepare the existing two-reviewer request pack
  after grounded candidate generation, with identities and other reviews hidden.
- Two independent-context Codex reviewers assessed the SCRUB-derived candidate and
  both rejected an unsupported checkpoint-cost failure condition. Results were
  imported, locked and finalized through the existing AI-review protocol; no human
  review, verified provider diversity, or memory admission is claimed.
- Quality prompt v4 assesses the potential to derive bounded experience; it no
  longer requires source authors to have already supplied a cross-domain rule.
  Abstraction prompt v7 preserves hypotheses versus demonstrated mechanisms.
- The shared model adapter no longer presents its JSON-format instruction as an
  output-like wrapper field, after a real response echoed that field into a strict
  schema. Original rejected outputs remain unchanged.
- The second source produced a candidate and automatic blind review pack, then
  also received two reject decisions. Prompt v8 records the resulting constraints
  on action granularity, conditional generalization and aggregate-metric claims;
  feedback-bound candidate revision and re-review are still pending.

## 2026-09-26 — source-screening to grounded abstraction workflow

- The bounded screening command can chain grounded candidate generation and can
  reuse a verified quality invocation for the exact same input when continuing
  only abstraction. It does not admit its own generated memory.
- Paper projections optionally normalize whitespace with raw/projected hashes.
  SCRUB's empirical packet now separates numerical results, caption and prose,
  avoiding interleaved PDF reading order. Historical failed attempts are preserved.
- Grounded abstraction prompt v6 distinguishes concise action labels from exact
  evidence quotations; publication-grade scientific effectiveness remains unproven.

## 2026-09-26 — real source screening and substantive quality criteria

- Added bounded project-ledger paper screening with retained rejections and
  qualification receipts. Fixed shared-ledger backend configuration exposure so
  explicitly enabled live calls are recognized by the runtime.
- Completed three real source-screening calls; two excerpt-format rejections and
  one schema-accepted qualify proposal, with no Taste admission. Human inspection
  is not claimed: operator assessment found role-counting insufficient.
- Reference-quality prompt v3 distinguishes substantive scientific support from
  semantic-role coverage. A publication's claims without supporting comparison
  details cannot alone establish strong evidence.

## 2026-09-26 — paper evidence to reference-quality inputs

- Added a reusable exact-passage preparation command for the existing quality
  screening schema, retaining PDF/text hashes and line selections outside the
  model's content projection. Output creation is exclusive; source admission is
  not inferred from schema validity or publication venue.
- Acquired three official unlearning papers and prepared development-only source
  packets. This adds source material, not a qualified library or new GPU result.

## 2026-09-26 — grounded deliberation in the live research entrypoint

- Added an explicit development library/profile pair to Native runs. Existing
  grounded transfer reasoning executes through the model-node project ledger and
  the same provider budget, then supplies a verified proposal to TasteController.
- Missing grounded pool or rejected reasoning falls back to intrinsic selection,
  never implicit raw retrieval. Inspection-only turns skip the semantic call.
- Learned-policy mixing and continuation of this new treatment are not enabled;
  online effectiveness and corpus qualification are not established by wiring.

## 2026-09-26 — shared-budget support for profiled Taste nodes

- The structured shared-ledger adapter now accepts complete generation profiles,
  honors their output limit, checks byte/context envelopes, and records profile
  identity. Unsupported deterministic seeds or oversized output requests fail
  before a call instead of silently ignoring the requested configuration.
- This enables the existing model-node runtime to share an experiment's provider
  ledger; it does not itself qualify a Taste corpus or establish policy effectiveness.

## 2026-09-26 — Native continuation with inherited budgets

- Added explicit continuation into a new run from a terminal interrupted Native
  trajectory at a complete post-action boundary. Task, provider and tool settings
  remain matched; pending execution or API reservations refuse this path.
- Candidate, completed attempts, provider ledger and action history are inherited;
  experiment, time, API and turn ceilings do not reset. An exclusive parent claim
  prevents two children spending the same remainder. Original evidence stays intact.

## 2026-09-26 — deduplicate source in multi-proposal history

- Real integrated run completed two experiments and auto-delivered the best source,
  then hit the 100 KB request bound before its next proposal. No third experiment ran.
- Native proposal context now replaces redundant/historical source bodies with
  explicit digest references while retaining latest written source and every
  experiment/review result. Full trajectory evidence remains untouched.

## 2026-09-26 — experimental delivery to writing buffer

- Automatic deliveries now include typed writing evidence, observation-only claims
  and explicit limitations using the existing semantic writing input contracts.
- All attempts and source-selection hash are retained. Development observations
  are not headline claims, formal evidence, or authorization to modify a manuscript.

## 2026-09-26 — automatic iterative experiment delivery

- Native and upstream iterative entrypoints now export and register measured best
  source and an all-attempt report after summarization, including interrupted agents.
- Pending execution defers delivery; baseline winners require explicitly verified
  baseline source or are marked unresolved. Original trajectories are never edited.

## 2026-09-26 — evidence-bound attribution drafting

- Added a proposal-only model node to draft scoped credit hypotheses from exact
  candidate evidence. It can abstain, cannot alter measured outcomes, and cannot
  admit experience or update policy. Existing attribution review remains separate.
- Added a one-call, 2 USD-liability bounded entrypoint for drafting or reviewing.
  Review packets can explicitly raise the bridge byte limit; agent defaults stay
  100 KB and all requests remain subject to the shared cost reservation.

## 2026-09-26 — live experiment observations enter Taste candidate compilation

- Added an observation collector using the existing prospective v2 compiler.
  Frozen predecision context, alternatives and measured results remain distinct.
- Compiled three real unlearning experiments into quarantined candidates. Credit
  stays not-attributable until separate review; no pseudo-preferences, automatic
  admission or policy update are generated from execution success.

## 2026-09-26 — replayable Taste abstention diagnosis

- Added a no-call historical assessment explainer that reproduces policy hashes
  against captured predecision states and refuses mismatched assessment receipts.
- The live allocation trajectory used identical failure-count-only features in all
  three decisions (probability 0.748887 versus threshold 0.75). Rich state coverage,
  not threshold relaxation, is the next policy-learning gap. No policy was changed.

## 2026-09-26 — bounded preference format recovery and completed allocation results

- Separated preference format repair from transport retries. Future Native runs
  allow one schema-repair call within their shared call/cost ceiling, with no
  transport retry or provider fallback. Existing backend defaults remain compatible.
- Exported the completed allocation run's measured best (original baseline).
  Its three experiments completed, but final ranking failed on a missing rationale;
  the original interrupted status is retained. All three policy assessments abstained.

## 2026-09-26 — one provider liability view for admission and reporting

- Centralized provider ledger accounting across request admission, Native progress
  and post-hoc review summaries. Completed calls use observed usage ceilings;
  unresolved requests keep their reservation instead of disappearing from reports.
- Malformed/missing liability or inconsistent ledger status fails explicitly.
  One focused no-call check passed; the existing DeepSeek failure now reports its
  retained reservation through the common progress helper. No new API call occurred.

## 2026-09-26 — alternate-provider review stopped on payment status

- Post-hoc review now accepts an explicit backend with recorded identity/config hash.
  One DeepSeek request for the existing source case returned HTTP 402 and no model
  answer. No retry or alternate credential was attempted; no model-quality inference.
- Preserved and project-registered the interruption and unresolved 0.326628 USD
  conservative reservation (not a charge). Future review exceptions produce a
  terminal failure record without exposing exception text or dropping reservations.

## 2026-09-26 — shared development agents accept explicit backend selection

- Added `--backend` to Native and upstream-agent development entrypoints, retaining
  their historical Qwen default. Contracts record requested provider/model and the
  configuration digest; provider fallback remains disabled.
- Native project registration now uses the selected model instead of hardcoded
  Qwen metadata, and rejects identity changes within an existing run. One focused
  no-call registration check passed. No cross-provider result is claimed and the
  active Qwen trajectory remains unchanged.

## 2026-09-26 — real experiment outcome attached to its prospective decision

- The allocation-policy development run's first experiment completed at 0.03783013,
  below baseline, charging 325.395 seconds. The existing two-phase capture wrote
  the outcome and completed projection without rewriting the pre-execution lock.
- Independent source analysis found the stated reset interpolates identical
  weights before retain fine-tuning. Preserved that finding separately with source
  hash; it was not injected into the agent or treated as an automated review.

## 2026-09-26 — Native can select among multiple concrete next actions

- Added opt-in two-to-four proposal batches, with distinct tool/argument pairs,
  bounded combined payload and complete candidate recording. Default single-action
  proposals remain unchanged, and the current live trajectory is not switched.
- Native's `--proposal-count` requests mutually exclusive actions from the same
  current state in one generation call, then lets the controller select exactly one.
  It does not execute a proposed sequence or multiply experiment/API call budgets.
- One targeted check selected Read over Write/Stop, preserved the source and
  verified that only one tool ran. Live multi-proposal quality remains unmeasured.

## 2026-09-26 — first live allocation decision abstained

- The prospective Native run reached a real experiment-versus-stop decision using
  the bound v19 adaptive-allocation head. It abstained with
  uncertain-pairwise-probability and zero score adjustments; base control continued.
- Added a source-bound policy-use report separating configured, assessed,
  abstaining, recommending and nonzero-adjustment events. Recommendation agreement
  is explicitly not evidence of a causal decision change or scientific gain.

## 2026-09-26 — learned allocation Taste reaches the real tool controller

- Added explicit development-family-policy loading with current Idea binding.
  Only experiment-versus-stop decisions route to the adaptive-allocation head;
  source editing, reading, review and final reporting retain the base controller.
- The real v19 policy loaded with a matching current Idea. One focused routing
  check passed; other unsupported scientific families are not labelled Full SciTaste.
- New runs record the exact policy, scope and fingerprint separately from precedent
  augmentation. Started a fresh prospectively captured development trajectory with
  the existing three-attempt/1,800-second/4-USD limits; no effect claim yet.

## 2026-09-26 — external iterative research completed and baseline delivered

- The real upstream ResearchAgent finished three measured candidates: 0.03931130,
  0.02902920 and 0.04008115, all below baseline 0.05392880. Execution charged
  1,674.612 seconds and provider liability 1.165032 USD; no extra attempt launched.
- Exported the verified original baseline with all rejected candidate outcomes.
  Both Native and external trajectories now have source-bound deliveries.
- Added a complete-trajectory development report with all attempts, cost and
  contract digests. Same task/provider settings are not a formal comparison;
  scorer repetitions are not independent research-agent trials.

## 2026-09-26 — measured baseline can be delivered when revisions regress

- Iterative export can resolve the unlearning baseline from its original collected
  execution receipts and an explicit source root. It reuses the scorer-result
  validator, checks declared baseline score/identity and every exported source hash.
- Verified the real baseline's three source files and measured 0.05392880486808182
  score without a GPU rerun. This supports negative-result delivery, not replacement
  of the agent's measured outcomes or selection of a worse generated candidate.

## 2026-09-26 — prospective Taste capture connects to Native execution

- Added opt-in `--capture-taste-trajectory`: freezes a current-Idea-bound development
  sampling plan before run registration, locks selected decisions before execution,
  and separately attaches terminal outcome receipts using the existing v2 APIs.
- The predecision log stays outcome-free. Pending execution retains its lock without
  fabricating a terminal result. Capturing evidence does not authorize learning or
  turn ordinary tool success into delayed scientific utility.
- One targeted Native controller/stop-path check verified real lock/attachment order
  and unchanged predecision content. No new model or GPU experiment was launched.

## 2026-09-26 — real iterative decisions reach Taste trajectory reconstruction

- Ran the existing sampling/reconstruction path on the completed Native trajectory.
  All nine decisions had verified exact input states, alternatives and bound
  execution outcomes. No missing-state or unbound-outcome findings remained.
- Kept the assignment retrospective-development: zero prospective foundations and
  no policy-training authority. Ordinary tool success and proxy improvements are
  not scientific lesson labels. Future-run prospective locking remains to integrate.

## 2026-09-26 — development reviews and deliveries are project-owned records

- Added revision-guarded, content-hashed artifact registration through ProjectRuntime.
  Post-hoc review entrypoints now register their results; the delivery CLI supports
  explicit project registration. Neither changes current paper/run aliases.
- Registered both real review outcomes and the frozen candidate delivery in the
  self-development project, with unverified semantics/development scope explicit.
- Added evidence-ledger entries separating observed iterative execution from the
  unsupported claim of reliable scientific model review.

## 2026-09-26 — deliver measured best source instead of last working copy

- Added an iterative-result exporter that recomputes selection from terminal
  attempt receipts, includes the original baseline, checks frozen source hashes
  and summary agreement, and preserves all attempts in a separate delivery.
- Exported Native attempt 002 without changing its run or the worse final working
  copy. Unverified agent prose remains separate; delivery is not semantic approval.
- A baseline winner is reported without substituting a worse generated candidate;
  baseline source resolution is explicitly required before exporting its code.

## 2026-09-26 — semantic correctness remains separate from accepted advice

- One real Qwen3.8 prompt-v2 review returned schema/policy-compliant advice but
  still labelled a negative-gradient update as ascent. Cost liability was 0.09492
  USD. Two selected post-hoc failures do not estimate population accuracy, but
  demonstrate that this reviewer cannot currently be trusted on the observed case.
- Tool observations now explicitly label acceptance as schema/provenance/policy
  compliance and set semantic_correctness_verified=false. No automatic code repair
  or learned-Taste admission follows from review acceptance.

## 2026-09-26 — first live intent review exposed a model reasoning failure

- A one-call post-hoc Qwen3.8 review of frozen Native attempt 002 cost 0.07566 USD
  conservative liability. It incorrectly endorsed the negative-loss/additive update
  as ascent and returned a disallowed action; the node rejected the proposal.
- Preserved the failure separately, without rewriting or rerunning the experiment.
  This is an operator-selected diagnostic case, not a blinded review-quality study.
- Review prompt v2 requests an explicit signed update derivation and null action
  recommendations. This change is not yet live-validated. Tool observations now
  return only accepted advice/status and record references, not duplicated request,
  source and raw response payloads.

## 2026-09-26 — optional implementation review reaches the Native tool loop

- Native development runs can explicitly enable `--enable-implementation-review`.
  The controller can select `Review Implementation` as a REVIEW action; disabled
  trajectories reject that proposal before execution.
- Advice binds the exact source, context and policy to persistent review records,
  returns to ordinary tool history, and neither edits nor launches experiments.
  It shares agent API limits and does not impose an always-on review gate.
- Added one offline interaction check for disabled/enabled routing, advisory
  observation, unchanged source and subsequent source revision. This is integration
  evidence, not live detection-quality or scientific-effectiveness evidence.

## 2026-09-26 — advisory calls share the research-agent budget

- Added SharedLedgerStructuredBackend for the existing serialized provider bridge.
  Structured advice consumes the same call limit and conservative liability ledger
  as agent actions; it cannot silently open an additional budget or retry a request.
- Preserves actual served model, response bytes/digest and usage. Missing model
  identity, provider tool calls and unsupported generation profiles fail explicitly.
- One offline check confirmed shared-budget exhaustion and duplicate-request
  rejection. Live shared-tool routing is still pending; active runs are unchanged.

## 2026-09-26 — three-attempt autonomous development loop completed

- Native completed three real remote unlearning experiments and selected attempt
  002 from their feedback. Scores were 0.04740873, 0.14658621 and 0.04562329;
  measured execution totaled 1,540.693 seconds, API liability 1.397604 USD.
- The final explanation still described the sign-discrepant implementation as
  ascent and inferred a narrow effective range from three trials. These are agent
  claims, not verified mechanism evidence or a learned-Taste improvement.
- Preserved every candidate, including the worse final working copy; the best
  measured candidate is the immutable attempt-002 snapshot, not that working copy.

## 2026-09-26 — optional source/intent review node

- Added ImplementationIntentReviewNode on the existing bounded ModelNode protocol.
  Inputs bind source bytes to digests and scoped evidence IDs; outputs are cited
  validity-threat proposals, not patches, execution authority or claim promotion.
- One no-API check exercised valid source citation and rejection of invented
  evidence. No live detection-quality claim follows from this fixture. The node
  is not yet connected to shared tools and did not alter the active iterative run.

## 2026-09-26 — iterative score gain with unresolved objective fidelity

- Native attempt 002 completed at development composite 0.14658621050 versus
  baseline 0.05392880487, charging 449.205 seconds. Forget-set accuracy remained
  0.99988 and the generated method's sign discrepancy persists; this is a proxy
  score gain, not verification of the stated forgetting mechanism or learned Taste.
- The model launched attempt 003 with a reduced 897-second ceiling from the
  remaining cumulative budget. No operator patch or additional experiment slot
  was introduced. Final run outcome is pending.

## 2026-09-26 — real negative-result revision observed

- Native iterative attempt 001 completed at composite 0.04740872958, below baseline,
  charging 453.198 execution seconds. The model then edited the candidate and
  independently launched frozen attempt 002. This is an observed multi-experiment
  feedback cycle; the full run and method effectiveness remain unresolved.
- Preserved an implementation/intention sign discrepancy in attempt 002 for later
  attribution; no operator repair was inserted into its running source.

## 2026-09-26 — external iterative adapter connected

- Pinned MLAgentBench now accepts a new `--task unlearning --iterative` run using
  the same v1.1 task, prior negative observations, three-attempt/1,800-second total
  execution budget and 4-USD API ceiling as Native. Legacy continuation cannot
  silently become a multi-attempt run. No external iterative run has started yet.
- Native iterative v1 independently proposed random-label forget training followed
  by retain recovery and reserved its first 900-second attempt. Outcome is pending.

## 2026-09-26 — live Native multi-attempt research entrypoint

- Native `--task unlearning --iterative` connects the v1.1 environment to separate
  remote attempt identities, cumulative execution accounting and all-attempt result
  summaries. It retains the best observed result including the original baseline.
- Started iterative development v1 with at most three attempts, 1,800 execution
  seconds, 900 seconds per attempt and 4-USD conservative API liability. The two
  observed negative candidates are supplied as task-local history, not learned Taste.
  Cached observations no longer inflate decision-context experiment trends.
- One focused no-call budget/snapshot check passed. Live multi-attempt completion
  is pending; external iterative integration has not yet been enabled.

## 2026-09-26 — bounded iterative experiment substrate

- Added opt-in task schema v1.1 with an explicit attempt count and cumulative wall
  budget; v1.0 remains a single-attempt contract. The new environment snapshots
  each candidate, reserves each attempt once, permits revision after measured
  terminal results, and limits subsequent attempts to remaining execution time.
- Pending/unknown-cost attempts block further resource use. Repeated unchanged
  source returns a cached result without double-charging. One focused check covered
  two changed candidates, immutable snapshots and a shrinking wall allowance.
- Added a three-attempt unlearning development contract. Live launcher integration
  is still pending; no multi-attempt model/API/GPU run has started.

## 2026-09-26 — external unlearning feedback loop completed

- Pinned MLAgentBench completed edit, ten-replica evaluation and final interpretation:
  composite 0.04139810110, below original baseline 0.05392880487; whole-run reservation
  478.048 seconds and recorded API liability 0.438732 USD. Its attempted post-budget
  edit was rejected and preserved in the trace. No method superiority is claimed.
- Both agent backends now have real independent-task execution evidence. Next
  shared-tool work is budgeted multi-experiment revision, not another single-run
  validation or retrospective expansion of these completed runs.

## 2026-09-26 — connect shared-tool outcomes to Taste decision records

- Shared-tool loops now persist the exact pre-decision state after context/proposer
  updates and bind terminal ExecutionResult records back to their ResearchDecision.
  An append-only decisions.jsonl supports the existing trajectory reconstruction
  interface while preserving the original pre-execution decision files.
- Unresolved execution is not promoted to a completed decision outcome. This is
  evidence plumbing, not automatic lesson admission or policy activation. One
  focused no-API check passed; completed historical runs were not rewritten.

## 2026-09-26 — Native unlearning feedback loop completed with adverse result

- Native completed five model-selected tool actions and ten real candidate replicas.
  Composite 0.03237085896 is below baseline 0.05392880487; whole-run reservation
  470.560 seconds is higher. The agent acknowledged the negative result and stopped.
- Recorded model-call liability is 0.401688 USD. No augmented Taste was enabled.
  Started pinned external MLAgentBench on the same task/baseline without exposing
  Native's candidate or result; external outcome remains pending.

## 2026-09-26 — Native independent-task agent execution started

- Added the measured original-method baseline and component metrics to the shared
  unlearning task before either agent consumed it. Both agents receive identical
  task information and the same isolated execution budget.
- Started Native unlearning shared-tools development v1 with Qwen3.8, one complete
  experiment and the existing 2-USD conservative API liability ceiling. Outcome
  is pending; this is not an augmented-Taste or formal matched study.

## 2026-09-26 — complete real unlearning baseline

- Remote baseline v2 completed all ten isolated candidate/scorer iterations and
  returned through ExecutionResult: composite 0.05392880487, test accuracy 0.88274,
  forgetting quality 0.05355605469, whole-run reservation 240.893 seconds.
- Preserved component metrics and ten replica receipts and registered the result
  in the self-development project. This validates an independent task backend,
  not an agent improvement, complete scientific workflow or formal comparison.

## 2026-09-26 — first real isolated unlearning evaluation started

- Completed official CIFAR archive verification and remote transfer. Fixed an
  actual upload failure on local rsync 3.1.3 without rerunning an existing job;
  v1 is retained as not-started, and v2 is a distinct baseline attempt.
- Baseline v2 is executing on remote 4090 GPU 3. Its first full candidate/scorer
  iteration completed with real data; ten-replica completion and score are pending.
  This run uses the original method, not an agent improvement or Taste result.

## 2026-09-25 — external agent shares the unlearning task backend

- The pinned upstream MLAgentBench launcher now accepts `--task unlearning` and
  uses the same task descriptor, allowed candidate surface, remote callback and
  1,800-second experiment budget as Native. Pre-experiment continuation cannot
  switch tasks. The default meta-learning route is retained.
- This connects both implemented agent entrypoints, not a completed matched
  comparison. Public CIFAR acquisition and the first measured baseline remain
  pending; no additional API or GPU workload was started in this change.

## 2026-09-25 — Native unlearning dispatch and observation-only recovery

- Native shared-tool launcher now accepts `--task unlearning`, using the independent
  task contract and remote evaluator rather than the meta-learning runtime. GPU
  budget follows the task wall ceiling; no new model call or GPU run occurred yet.
- Added a one-launch remote callback binding exact candidate/runtime inputs, SSH
  launch identity and collected receipts. Reinvocation observes the existing job.
  Shared tools preserve unresolved receipts and append observation updates without
  calling the launch callback twice. One focused no-call check passed.

## 2026-09-25 — unlearning evidence return adapter

- Converted collected unlearning receipts into ExecutionResult with task-bound
  contract identity, all component metrics and explicit execution cost. Missing
  terminal evidence remains unresolved; it cannot become a zero score or trigger
  a relaunch. Success requires ten replica receipts and a consistent composite.
- Added terminal elapsed-time accounting to the supervisor, including failed or
  timed-out runs. One focused receipt-conversion check passed. The agent launch
  callback is not yet connected and no live unlearning result is claimed.

## 2026-09-25 — unlearning task registration and remote staging

- Added the independent shared-tool task contract, with an unknown measured
  baseline rather than importing an upstream score from a different seed protocol.
- Staged official source, two verified checkpoints and forget indices on 4090-2.
  The evaluation supervisor now records candidate/runtime digests and refuses a
  busy or mismatched GPU before launching. The dataset is still downloading;
  no experimental score or agent-comparison claim has been added.

## 2026-09-25 — remote unlearning evaluation entrypoint

- Connected verified public assets, offline upstream scoring, allowed-data staging,
  ten isolated candidate workers and tensor-only handoff in a remote CLI. The
  supervisor bounds the entire evaluation (default 30 minutes) and records terminal
  process status separately from scientific score. No retries or Kaggle submission.
- Deployed the trusted runtime sources under the 4090 host's dedicated unlearning
  directory. Dataset transfer/verification and the first live evaluation remain
  pending; deployment is not evidence of an achieved experiment score.

## 2026-09-25 — tensor-only unlearning candidate exchange

- Implemented an evaluator-side method proxy and candidate-side GPU worker.
  Only retain/forget/validation examples are exported; candidate Python is not
  imported by the scorer. Output archives require exact model tensor inventory,
  shapes and dtypes, finite values, bounded uncompressed size, and regular files.
- Ten replicas have explicit independent seeds and immutable per-attempt receipts;
  failed slots are consumed. This seed schedule and eval-mode handoff are disclosed
  development adaptations, not bitwise upstream equivalence. One CPU exchange
  check passed. Remote sandbox launch integration and actual scoring remain open.

## 2026-09-25 — offline unlearning development scorer extraction

- Added digest-bound extraction of the upstream development scorer, preserving
  every scoring function while excluding Kaggle authentication and submission.
  Its ten-model Gaussian-reference proxy is not a private competition score or
  a certified privacy measure.
- Offline evaluator loaders preserve splits and transforms, disable downloads
  and use numeric-only indices and weights-only checkpoint loading. Candidate
  isolation and remote execution remain pending; this is not a completed run.

## 2026-09-25 — explicit task contracts and independent task assets

- Shared research tools now accept a typed development task with source group,
  metric direction, baseline, exact writable/required files, execution mode and
  wall ceiling. A model.py entrypoint is no longer required when a task is bound.
  Both current launchers read one task description instead of extracting a prompt
  from another script's AST; the original visible prompt is preserved exactly.
- One focused check covers a minimizing CPU task with solver.py and a protected
  scoring file. Execution modes describe the contract; a real backend is still
  required for each new task and cannot be inferred from this check.
- Acquired the two official ~45 MB CIFAR-10 ResNet-18 checkpoints and forget indices
  for MLRC machine-unlearning development. CIFAR download is pending. No Kaggle
  login/submission, checkpoint loading or new GPU experiment was performed.


## 2026-09-25 — Native shared-tool loop completed with adverse evidence

- Native independently completed seven tool turns, 1,000 predictions, official
  scoring and a model-backed final decision. Score 0.09871478696 equals the external
  candidate's, below the 0.18487357790 baseline. API liability ceiling: 1.200156 USD.
- Project evidence ledger C8 and its detailed development record distinguish
  executable engineering from method effectiveness. Neither run used augmented
  Taste; neither is promoted to the paper's main comparison table. Mechanistic
  explanations produced by the agents remain hypotheses, not verified findings.


## 2026-09-25 — evidence-derived tool-loop state for bounded Taste integration

- Shared-tool decisions now expose remaining experiments, actual execution
  failures, measured score trend and comparison to a declared baseline through
  the existing Taste decision-context schema. Metric direction must be explicit;
  missing scores/confidence remain unknown rather than inferred from generated code.
- Inspected the current v19 policy, not an older refresh: only adaptive allocation
  has sufficient recorded support. Other Taste dimensions are not ready, and this
  change does not enable or claim Full Taste. The running Native Base is unchanged.


## 2026-09-25 — Native independently requests its shared-tool experiment

- The live Native loop selected file inspection, a generated normalization edit
  and a remote experiment through the actual controller. GPU ingestion was
  confirmed live. Its candidate is very close to the external agent's; no claim
  of a better idea or method effect follows from successful dispatch.
- The development summarizer now supports both Native and upstream trajectories,
  preserving their separate identities and requiring successful edit/experiment/
  final-response evidence rather than mere tool names to report loop completion.


## 2026-09-25 — Native proposes, selects and executes shared-tool actions

- Added a SciTaste-owned tool loop: a typed model proposal becomes a candidate,
  the real TasteController selects it or STOP, and Native executes the selected
  action only. Decisions, tool outcomes and state revisions are persisted.
- The live Native entry point reuses the external development task prompt and
  initial candidate, uses one shared budget ledger for proposals and rankings,
  and reserves at most one remote experiment. JSON formatting and the two-stage
  controller are explicit Native policy differences, not hidden helper calls.
- Started `native-shared-tools-development-v1`. It is Native Base, not augmented
  Taste or formal method evidence. One no-call focused check demonstrated that
  the actual controller can reject a proposed edit without modifying the file.


## 2026-09-25 — actual upstream edit/experiment/feedback loop completed

- MLAgentBench's restricted-tools development continuation completed 1,000
  predictions and official scoring: 0.09871478696, below historical baseline
  0.18487357790. Its own reflection acknowledged the adverse result and its
  final response reported the measured candidate score, not an invented gain.
- After feedback it attempted another edit; the frozen-candidate boundary
  rejected it. No second experiment ran. Total observed API liability ceiling,
  including v1, was 0.983712 USD. Source/logs/negative evidence remain intact.
- This closes one adapted upstream development loop, not matched framework
  comparison, Taste benefit, or the complete research-to-paper objective.

## 2026-09-25 — Native dispatch into the shared research tools

- Added a Native action handler for the same file/experiment/final-answer tools
  consumed by the external agent. Selected actions bind the interface fingerprint;
  project identity, action type and experiment budget are enforced before dispatch.
- Remote experiment status, cost and measurements are preserved rather than
  converted into a generic tool-success receipt. Final claims remain non-measurements.
- One focused no-model/no-GPU check exercised actual Native file access and its
  execution store. Shared execution is available; a matched controller study is not
  implied and still needs equal initial information and action-generation conditions.


## 2026-09-25 — framework-independent research tools

- Extracted the candidate tool environment into SciTaste's own `research_tools`
  module, removing its runtime dependency on upstream MLAgentBench schemas. The
  upstream adapter retains a compatibility name and its actual agent-loop check
  still passes. This does not change the already-running v2 experiment.
- New runs record the exact tool interface, listed paths and resource limits.
  This enables shared tooling for subsequent Native/external-agent comparisons;
  it does not retrospectively make the current development runs matched.


## 2026-09-25 — upstream agent independently edits and requests remote execution

- The resumed actual ResearchAgent wrote a support/prototype/query normalization
  intervention and invoked Run Experiment itself. The isolated remote ingestion
  process was confirmed live on 4090 GPU 3. No final score is available yet.
- Added an evidence-derived development summary separating executor score, agent
  claims, completed tool sequence, continuation costs and unresolved reservations.
  It deliberately refuses to label these unequal development conditions a formal
  Native-versus-agent comparison or a full idea-to-paper result.


## 2026-09-25 — release resolved reservations and continue upstream state

- The first live upstream run stopped after four file-navigation actions: the
  bridge incorrectly kept full pre-call reservations after usage was known.
  Seven completed calls cost 0.197436 USD under the conservative token convention;
  no source edit or GPU experiment occurred. The terminal record is retained.
- Completed calls now release unused reservation, while unresolved calls remain
  charged. The v2 continuation imports the exact upstream checkpoint and tool
  trace, subtracts prior observed cost/calls from the original budget and refuses
  continuation when any remote experiment or unresolved API request exists.


## 2026-09-25 — actual upstream agent with isolated experiment tools

- Added a restricted MLAgentBench tool environment: listed candidate files only,
  bounded Python writes, immutable one-attempt experiment reservation and separate
  agent claims versus measured results. No shell or arbitrary host paths are exposed.
- Added a pinned upstream ResearchAgent launcher using its real planning/reflection
  loop and the existing remote Native isolation/collection implementation. The
  tool adaptation and unmatched development budget are explicit, not formal evidence.
- One no-network test exercised the actual upstream loop through read and final
  actions. Started `mlagentbench-restricted-tools-development-v1` with live Qwen,
  up to 12 steps, 2 USD conservative API reservation and one remote experiment.


## 2026-09-25 — measured negative outcome and external-agent provider bridge

- The adopted candidate completed 1,000 predictions and official scoring:
  0.1294942435 versus previous baseline 0.1848735779. The actual Qwen controller
  retained the baseline and stopped. New API liability ceiling was 0.020292 USD;
  original generation/adjudication costs remain separate in ADOPTION_RESULT.json.
- Added a provider bridge for imported upstream MLAgentBench function references,
  preserving its planning/reflection implementation and recording served model,
  prompt, response and persistent conservative call reservations. It does not
  replace the upstream agent or authorize its tools. One no-network focused check
  passed; full isolated agent execution is not yet implemented.

## 2026-09-25 — execute an explicitly adopted reviewed candidate

- Added a separate adoption entry point for terminal, unexecuted development
  candidates. It binds the exact adjudication and checks the complete method tree
  against the frozen baseline plus reviewed replacements, including untouched files.
- Launched the v5 variance-weighted candidate on remote 4090 GPU 3 under a new
  execution contract; original v5 remains terminal. Imported API costs are recorded
  separately and do not trigger regeneration or a duplicate review call.
- This is a manually connected development continuation, not an uninterrupted
  autonomous trajectory, formal comparison, or demonstrated Taste benefit.

## 2026-09-25 — bounded cross-model scope dispute resolution

- Added a separate adjudication node resolving every initial review finding
  with exact candidate-code support. Optional Native integration requires a
  distinct configured model, existing deterministic boundary admission and
  reserved budget; it grants no additional code correction or new task authority.
- DeepSeek returned HTTP 402; registered current account unavailability in the
  resource registry. A separately recorded Qwen3.7 adjudication dismissed both
  v5 findings. This read-only development result does not reopen v5 or certify
  method quality. No GPU was launched.
- One focused check covers missing findings, uncertain dispositions and fabricated
  quotes. Historical model responses and failure records remain unchanged.

## 2026-09-25 — automatic recovery from deterministic preparation rejection

- Routed compiler/boundary rejection into the same one-correction allowance as
  semantic review, retaining rejected code and child process output. Unknown
  connection failures are not automatically treated as repairable code defects.
- The real v5 successor corrected its boundary violation automatically and
  produced an admitted inference-only candidate. A later semantic review remained
  disputed; it stopped without GPU and without manually altering the candidate.
- Unresolved/invalid scope reviews now publish terminal project records rather
  than only raising exceptions. Two focused control-flow checks passed.

## 2026-09-25 — caller-owned inference-only code boundaries

- Added an explicit Python AST edit boundary independent of model review advice.
  The MLRC inference profile freezes training, original helpers, backbone and
  module structure while allowing selected inference methods and new helpers.
- Passed the boundary into controller context and generation constraints; its
  file hash is frozen in the run contract and the resolved candidate is checked
  before materialization. Rejection leaves an admission-failure artifact.
- A bounded check on the real reference admitted unchanged/inference edits and
  rejected a training-entry change. No API or GPU call; AST preservation is not
  a proof of all runtime semantics or of scientific effectiveness.

## 2026-09-25 — original-source multi-edit patches

- A real preparation-only successor again reached automatic review/correction,
  then failed its schema contract before GPU. Retained both the multi-edit
  rejection and reviewer advice that incorrectly expanded inference into training.
- Added output schema 1.2: multiple non-overlapping exact spans in one original
  file resolve to one materialized replacement. No fuzzy matching, overlapping
  edits or full-file/local mixtures; normal limits apply to resolved file bytes.
- Four focused checks cover original-coordinate behavior, overlap rejection,
  review grounding and correction limits. No past rejection is relabeled success.

## 2026-09-25 — exact local code patches and caller-aware scope review

- The real successor consumed prior negative feedback, generated an inference
  variance-weighting proposal and invoked automatic review/correction. It failed
  before GPU because the correction supplied a snippet as a full-file replacement;
  its one correction allowance remains exhausted and the failure is retained.
- Scope review now admits exact quotations from visible unchanged callers as
  well as edited files. Re-admission reused the saved model response, with no
  extra call or duplicate cost charge. Semantic false positives remain possible.
- Added backward-compatible patch output schema 1.1 with unique exact local
  find/replacement edits, resolved against immutable source before normal limits,
  syntax checks and execution. Correction feedback now includes the rejected
  implementation. Three focused tests cover bounds, grounding and local matching.

## 2026-09-25 — carry measured Native outcomes into the next iteration

- Added an explicit predecessor-loop input. Its terminal experiment must match
  a verified Native record, including execution-record metadata, before entering
  the next controller state and code-generation feedback. The immutable run
  contract binds the imported evidence rather than trusting a free-text score.
- Successor hypotheses must specify statistic populations, computation and
  insertion points, training/inference behavior, fixed components and a
  falsification criterion. Prior failed interventions remain visible.
- Started a separately identified proposal-only successor using the actual
  centering failure and opt-in scope review; no new GPU launch is implied.

## 2026-09-25 — model-backed hypothesis/code alignment review

- Added a structured, exact-code-grounded review node and recording CLI with no
  execution authority. Integrated an opt-in Native gate with one bounded code
  correction, retained rejected source, re-review and cumulative call accounting.
- Two real retrospective calls rejected both original and corrected examples:
  the first caught the extra query intervention; the second exposed an ambiguous
  hypothesis term and overinterpreted it. Retained both judgments. Updated future
  prompt to abstain on ambiguity rather than invent a new experimental scope.
- Two focused tests cover quote/coverage validation and correction limits. No
  new GPU run, general reviewer reliability or autonomous repair success claim.

## 2026-09-25 — real Native development iteration completed

- Completed generated hypothesis → selected code → isolated remote execution
  → model post-outcome decision. Centering scored 0.048716 against prior baseline
  0.184874; controller chose STOP. Original receipts, logs and 1,000 predictions
  are collected and content-bound. The implementation correction was directed
  by the main window; this is not Full Taste or idea-to-paper proof.
- Bound future official scorer processes to four CPUs and thread pools after
  observing excessive host-wide threading. A small subprocess check confirmed
  affinity without rerunning GPU work; existing run bytes remain unchanged.

## 2026-09-25 — apply the replacement GPU host to the resource registry

- Added the observed eight-device RTX 4090 host to immutable compute catalog
  v15 and the self-development project binding; applied both through the normal
  resource runtime with predecessor history preserved.
- Remote 4090 is the preferred experiment destination. Old remote/local GPUs
  remain inventory, and the recorded free storage is not a capacity reservation.
  No model choice or formal experiment assignment changes with this amendment.

## 2026-09-25 — API hypothesis generation in the Native development loop

- Added API candidate concretization before existing controller ranking, with
  protected executable identities and exact candidate-response replay. Fixed
  candidate-specific JSON parsing and round-trip recording; two focused tests
  cover replay without a second call and rejection of candidate-ID mutation.
- Added a bounded Native development driver composing controller selection,
  code proposal, isolated remote execution and post-outcome selection. Its
  first live controller selected STOP; that outcome is retained, not overridden.
  The successor enables hypothesis concretization on the same consumed task;
  it is workflow development, not a matched comparison or Full Taste evidence.
- The successor selected a generated support-prototype-centering hypothesis.
  After one recorded implementation-scope correction, the isolated remote
  runner was observed alive on GPU 3. No terminal score is claimed at launch.
  Both trajectories are registered through ProjectRuntime; API accounting
  includes the rejected proposal as well as the corrected proposal.

## 2026-09-25 — remote experiment feedback in the Native action interface

- Added a remote MLRC handler to the existing Native executor with explicit
  candidate/project binding, pre-launch budget checks, durable at-most-once
  claims and reconnect-without-relaunch behavior. Candidate launch requires
  the isolated bundle path and an explicit launch switch.
- Consumed the real completed Euclidean result through Native ANALYZE and
  verified its Native execution record, without retraining or claiming a new
  native experiment. The complete controller loop remains unexecuted.
- Added a thin action CLI and three focused tests for reconnect, historical
  accounting and project/action/budget rejection; no full-suite run.

## 2026-09-25 — isolated generated-candidate execution

- Required Bubblewrap for MLRC agent-candidate ingestion: explicit read-only
  inputs, private network/process namespaces, cleared environment, selected
  GPU-only device bindings, bounded CPU/file size and an independent output root.
  There is no direct-host fallback; output links cannot enter host scoring.
- Verified one real remote CUDA tensor operation with the intended filesystem,
  environment and device restrictions. No research experiment was repeated.
  Aggregate RAM/disk quotas and formal held-out label isolation remain outside
  this development boundary; complete-agent runs are still pending.

## 2026-09-25 — completed visual fork and reproducible image dataset

- Completed both frozen remote arms: Euclidean 0.184874, normalized 0.106298.
  Preserved the adverse result, joined the pre-execution choices to official
  scores, and registered the project run as completed without a retry.
- Added a verified outcome-to-dataset export preserving exact image inputs,
  separate private keys, source attribution and internal-only rights limits.
  The real exported dataset reproduces both policy scores without new calls.
- Recorded the main-window choice not to launch the nearby cosine-temperature
  candidate. It stays unexecuted, with no borrowed score or Taste-effect claim.

## 2026-09-25 — observed GPU outcome to model-generated candidate

- Completed the 4090 Euclidean branch with 1,000 official predictions and
  normalized balanced accuracy 0.184874; the paired normalized branch runs next.
- Extended the existing research-patch node to the Meta-Learning method-only
  surface, retaining legacy Perception defaults and exact structured recordings.
  One real Qwen3.8-Max call proposed cosine logits from the measured baseline.
- Registered the proposal but deferred GPU execution pending the overlapping
  normalization experiment. Different training-logit scales prevent score reuse;
  the model's expected gain is not measured evidence or a full-agent result.

## 2026-09-25 — complete-method candidate scorer bridge

- Added an MLRC Meta-Learning candidate-package route that freezes a complete
  agent method tree against the unchanged official development runtime and
  data contract, rather than reducing an agent to a two-action prompt.
- Bound candidate system revision, trajectory and budget provenance while
  explicitly leaving external-agent identity unverified. Packaging is not a
  sandbox and does not authorize execution; the active GPU pair is unchanged.

## 2026-09-25 — 4090 migration and project-owned experiment collection

- Verified the user-supplied eight-card 4090 host and staged unchanged MLRC
  development code/data under `/data/zfx/scitaste/mlrc-meta-dev-20260925`.
  Cancelled the old 3090 queue before any arm ran; preserved its cancellation
  receipt and updated the project run to cancelled. Hardware and Python patch
  changes have an explicit pre-execution resource amendment.
- Added remote result collection with live PID checks, cancellation handling,
  official outcome scoring and real project-run status updates; no relaunch or
  retry is implied by collection.
- Exported a portable consumed NewtonBench development dataset with separate
  participant/scorer trees, provenance and quality limitations. Existing direct
  and planning submissions reproduce their previous scores without API calls.

## 2026-09-25 — real image decisions and remote experiment queue

- Connected content-bound image evidence to direct and planning API calls.
  Four actual MLRC development images reached Qwen3.7-Max; direct chose
  Euclidean prototypes and planning chose normalization before GPU outcomes.
  Three calls consumed 4,958 tokens under a USD 0.061392 conservative cost ceiling.
- Staged 112,321 development files and installed a dedicated remote Python 3.12
  environment with torch 2.5.1+cu124. The remote queue waits for a card without
  an active compute process and runs both frozen branches once under bounded
  time limits. Its current status is waiting, with no GPU outcome yet.
- Preserved valid negative official normalized-accuracy scores in the launcher
  and added the exact outcome-to-decision scoring entry point. A waiting-only
  predecessor queue was cancelled before execution to apply that parser fix;
  all experimental method, data and scorer bytes remain unchanged.
- Enabled exact structured response recordings for subsequent baseline runs.
  The initial image calls retain decisions/usage/hashes but lack raw bodies and
  intermediate estimates; no exact-replay claim is made for those calls.

## 2026-09-25 — independent SciTasteBench development policy runner

- Added real direct, source-disjoint outcome-reflection, and two-stage planning
  model-call paths over the same outcome-hidden decision request, with
  per-case provider receipts and explicit failure rows. This is decision-policy
  comparison, not an end-to-end Auto Research system comparison.
- Kept missing inference prices as unknown in submissions and summary instead
  of manufacturing zero-dollar costs. Qwen3.8-Max then completed direct and
  two-stage planning on the same 30-case NewtonBench development cohort.
  Planning changed only one decision, lowering cluster regret 0.106355 to
  0.095253 while more than doubling the conservative API-cost ceiling.
  Prospective learning, tool search, visual forks, and formal claims remain open.
- Partitioned the consumed NewtonBench development cohort by independent task
  group before reading source outcomes. Fifteen source episodes and 15 disjoint
  target decisions supported a real Qwen3.8-Max reflection run. Reflection
  changed 0/15 direct actions and matched direct regret 0.117475 while raising
  the conservative cost ceiling from USD 0.180816 to USD 0.859236. Preserve
  this negative retrospective result; do not tune on its opened targets.
- Prepared a real-image MLRC Meta-Learning development fork from exact upstream
  ProtoNet bytes: original squared Euclidean geometry versus L2-normalized
  query/prototype geometry, with only one helper file changed. No branch score
  exists yet. Read-only remote observation found all eight RTX 3090s occupied,
  so the job was not launched and was not moved to the local GPU.
- Packaged the unchanged official ingestion/scorer, the two branch trees, a
  dedicated Python 3.12 dependency lock, and a fail-closed remote branch
  runner. The runner requires an idle GPU and 1,000 official predictions,
  records failed attempts without overwriting them, and has not been launched.
  Remote system Python lacks torch; a later observation still found all eight
  GPUs fully occupied.
- Superseded the initial execution bundle with v3 after binding every
  transferred development image byte: 112,321 files and 1,824,250,806 bytes
  have one deterministic tree digest, checked again remotely before GPU use.
  V3 also fixes relative output paths in the runner; no GPU result exists yet.
- Clarified that the MLRC visual fork is a CVPR-facing evaluation slice of a
  domain-general Auto Research system, not a vision-only SciTaste branch.
  The remote eight-worker `pt_elastic`/GRPO job is separate from SciTaste and
  must not be preempted.

## 2026-09-24 — CVPR benchmark and project exit criteria

- Separated the engineering-complete SciTasteBench decision instrument from a
  scientifically validated benchmark release and from end-to-end agent
  comparisons on external tasks. Recorded exact remaining data, scorer,
  independent-baseline, visual-fork, and reproducibility deliverables.
- Made prospective idea/experiment effectiveness and a jointly inspected
  publication-quality paper separate final project gates; passing software
  checks or rendering a PDF is insufficient.
- Set the registered remote 8×RTX 3090 host as the default for future GPU
  experiments. The local 3090 remains inventory/history, not the next launch
  route; exact remote allocation must be bound before execution.


## 2026-09-24 — real vision development evidence reconciled

- Corrected the historical E2-v6 handoff that still said no MLRC run had
  started. The self-development project already has real one-task Perception
  development arms and an adverse adaptive-policy ON/OFF result; neither is
  Full SciTaste formal evidence or a positive RSI generation.
- Updated the project evidence ledger, scientific case, manuscript-result
  buffer, and CVPR claim gates with the executed scores and method identities.
  The paper's unfilled formal result cells remain unfilled.
- Identified the official MLRC Meta-Learning development split as the next
  independent visual-task route: its 20 acquired development archives exclude
  AWA, while its official test split and AWA license gate remain closed. Added
  a direct, exact-archive-hash materializer for this development split and
  published all 20 image datasets (1.824 GB expanded) to an isolated project
  workspace. The unchanged official Python 3.12 GPU baseline completed 1,000
  development tasks at normalized balanced accuracy 0.207025; its native
  scorer file is retained separately from formal system evidence.


## 2026-09-24 — general SciTaste architecture and recursive Taste succession

- Restored the domain-general SciTaste research claim in the CVPR manuscript;
  visual tasks are its current evaluation domain, not its controller definition.
- Added a runnable, outcome-hidden parent-versus-candidate Taste policy
  selector with frozen task splits, task-cluster regret, accept/reject lineage,
  and separate reserved transfer readout. Selection updates only the
  development parent; deployment and RSI effectiveness remain unclaimed.
- Added a no-call CLI and focused tests for accepted, rejected, reused-group,
  and reserved-transfer behavior. The existing opened NewtonBench replay is
  not relabeled as a fresh RSI result.
- Extended the common decision request with optional, content-verified
  pre-decision media artifacts, so visual tasks need not be reduced to textual
  error descriptions. Older text-only request identities remain compatible.

## 2026-09-24 — CVPR 2027 venue pivot and bounded RSI positioning

- Added explicit project venue retargeting that atomically replaces the target
  and deadline schedule while preserving the prior venue contract and reason.
  The self-development project is now scheduled for CVPR 2027 registration on
  November 10, paper on November 16, and supplement on November 23 (AoE).
- Added a provisional, exact-hash CVPR venue bundle from the official CVPR 2026
  author-kit tag. Venues without mandated statements no longer need an invented
  paper statement. The self-development paper now renders in anonymous CVPR
  double-column style with separate supplemental material.
- Reframed the manuscript around vision research tasks and distinguished
  Scientific Taste from recent recursive harness self-improvement. No vision
  effectiveness or RSI result is claimed; the paper's empirical cells remain
  unfilled until admissible vision-task and decision-policy studies exist.

## 2026-09-24 — SciTasteBench independent decision-method boundary

- Added an outcome-hidden decision request and private scoring-key split for
  scorer-owned objective forks. Independent decision policies can now receive
  the same visible state, action meanings, native fallback, and budget without
  seeing replicate outcomes or action utilities.
- Added complete-coverage scoring by independent task cluster, including
  abstention, explicit method failures, tie-aware accuracy, and inference cost.
  The no-call CLI prepares separate public/private artifacts and rejects mixed
  execution or scorer contracts; it does not implement or claim results for
  independent reflection/search methods.
- Restructured the self-development manuscript around conditional scientific
  judgment and separated empirical result slots from project-side run history.
  Historical null studies remain in the project's evidence buffer.

## 2026-09-18 — Typed scientific-situation transfer

- Replaced coarse stage/status matching with a decision-time scientific-situation contract over
  hypothesis structure, evidence relation, epistemic bottleneck, identifiability, budget pressure,
  and terminal readiness, grounded by exact prefix quotes.
- Kept target branch outcomes outside both abstraction and selection; scorer-owned shared-prefix
  action forks remain the only utility authority.
- Added cross-task, within-fork-normalized transfer with explicit support, margin, uncertainty, and
  abstention gates, plus a separately gated model-synthesis variant.
- Retained both twelve-state replays as consumed development. Deterministic transfer passed three
  of four authorization gates; model synthesis collapsed to one admitted decision. Neither opens a
  fresh confirmation split.
- Audited all 35 objective forks against common seven-action support and practical separation.
  Only three consumed states across three task clusters remain action-identifiable development
  candidates; none has repeated branch rollouts, so none is formal evidence. Transfer now compares
  actions on one common source population, collapses correlated prefixes by task cluster, preserves
  lower-is-better metric direction, and abstains when common support is absent.
- Added full-context invariant-fact review and a boundary-only negative control to SciTasteBench
  construction. No current natural pair passed both views, so generated counterfactual utilities
  remain outside the formal benchmark.
- Completed the frozen, source-disjoint 30-proposal SciTasteBench feasibility kill test across all
  three axes and six operational contexts. Zero proposal passed deterministic admission, so the
  reconstructed-pair route is closed without proxy review or post-hoc repair; its 30 API responses
  remain consumed development evidence and cannot populate paper result tables.
- Rebased SciTasteBench on scorer-owned executable forks: a content-hashed shared prefix, stable
  action menu, matched tools and budget, at least three intention-to-treat continuations per
  action, a common official scorer, practical equivalence, and task-clustered inference. Added
  publication-scale objective-fork and claim-separation figures.
- Pinned the official ScienceAgentBench code and current 102-task verified annotation split. Its
  official execution archive remains unavailable through the published anonymous link, so no
  substitute scorer or broad cross-domain claim is authorized.
- Added the formal objective-fork schema 3.0 contract: content-bound task, environment, code,
  prefix, executable action definitions, tools/budget/horizon, scorer transform, split,
  contamination audit, balanced seed blocks, action-compliance traces, and intention-to-treat
  outcomes. Legacy one-rollout forks remain development only.
- Moved source-to-target action semantics before value estimation and bound the admitted maps into
  the downstream `TasteControlPacket`. The formal gate now uses paired best-minus-runner-up
  uncertainty rather than a marginal action error; missing or inconsistent evidence becomes a
  zero-adjustment abstention.

## 2026-09-16 — Prospective adaptive-allocation activation v2

- Separated T0/T1 research workloads from A0/A1 Taste-controller adaptation;
  SciTaste does not require a trained 7B--9B LLM as its core controller.
- Added prospectively assigned EXPERIMENT, REFINE, and first-approved-STOP
  strata with allocation-local credit and no retrospective turn harvesting.
- Added fresh NewtonBench task identities and a versioned source-registry
  extension path for the activation cohort.
- Replaced generic small-model policy admission with an identity-distinct
  DeepSeek-V4.1-Flash/Qwen3.8-Max live panel and separate review API usage
  accounting.
- Preserved the earlier transport truncation and retrospective semantic
  diagnostics as development evidence rather than silently retrying or treating
  them as policy/effect evidence.

## 2026-09-16 — SciTasteBench four-layer causal contract

- Froze SA--D--L--P as the ICLR evaluation chain from grounded precedent to
  externally scored complete research projects.
- Registered five separate headline endpoints, including budgeted decision
  regret and behavior-mediated objective progress, without an aggregate score.
- Replaced Visual in the headline context population with resource allocation
  and pivot/continue/stop decisions, kept those six lifecycle contexts distinct
  from the existing seven-family Taste judgment ontology, and specified a
  36-case natural development release before formal power analysis.
- Kept AI review explicitly nonhuman and retained the existing 24-target pilot
  as incomplete-family development evidence.
- Added backward-compatible SciTasteBench v4 fields and runner metrics for
  decision context, Taste judgment, AI-panel authority, hidden action utility,
  abstention, and paired budgeted-regret reduction.
- Materialized the outcome-separated natural development intake without model,
  API, GPU, or formal-split access: 370 candidates collapse deterministically
  to 141 source-group representatives across three domains, with 101 groups not
  assigned an exact prior Track-A role and all observed outcomes retained in a
  scoring-only vault.
- Froze the causal interpretation behind the five endpoints. Strong-title
  admission now requires evidence that structure beats identical raw bytes,
  applicability beats high-quality mismatched advice, delayed credit beats
  both no-update and shuffled controls, and behavior-mediated Taste shifts the
  objective progress--budget frontier. Null signatures contract the claim
  instead of being hidden by an aggregate score.
- Added and executed resumable outcome-blind development screening over the 101
  unused natural source groups. Qwen3.8-Max and GLM-5.3-Flash each received
  thirteen fixed, zero-retry batches with separate identities and no outcome
  vault access. Exact requests, raw responses, terminal receipts, token use,
  latency, and bounded cost are retained locally.
- Replaced generative copying of long source hashes with a deterministic,
  all-batch identity normalizer. It admits only a unique candidate-ID bijection,
  strips a single allowlisted envelope field, normalizes irrelevant fields on
  explicitly excluded items, changes no semantic label, and preserves the raw
  rejected receipts. The resulting cross-model disagreement reveals a real
  construct gap between experiment design and resource allocation; allocation
  remains blocked rather than relabelling cases to meet a quota.
- Added a disagreement-only third-model panel that bypasses exact primary
  agreements, uses ordinal response positions, retains both primary judgments
  and the adjudicator resolution, and prevents target outcomes or the formal
  split from entering the request. The first DeepSeek-V4.1-Flash launch stopped
  before transport at zero tokens and zero cost because the required local
  credential is absent; that operational failure is retained rather than
  relabelled as a model result or silently retried.
- Fixed the adaptive-policy campaign's first real trajectory handoff after it
  exposed two legitimate task-ID namespaces: the stable cohort alias and the
  exact runtime task-document ID. The terminal receipt and episode batch now
  agree on the hash-bound runtime identity while campaign state retains its
  alias; the completed trajectory was adopted without another provider call.

All notable changes follow [Keep a Changelog](https://keepachangelog.com/) and
semantic versioning.

## [Unreleased]

- Completed the first matched complete-system ResearchClawBench study across ten
  held-out domains and 20 Qwen3.8-Max agent arms. All agent trajectories and
  scoring receipts are retained in project-owned evidence archives.
- Added fail-closed official-score validation and a separate source-bound
  rescoring layer after the original judge provider failed; transport or parse
  failures can no longer become scientific zeroes.
- Recorded the preregistered formal null without claim inflation: Full SciTaste
  averaged 21.532 versus 20.865 for Native Base, with paired change +0.667,
  95% task-bootstrap interval [-1.933, 2.947], and six wins in ten tasks.
- Kept `perceptual-visual-relexing` outside the SciTaste method and current
  benchmark. It is the first preferred independent idea-to-paper completeness
  validation only after `scitaste-self-development` reports
  `top_venue_evidence_loop_complete=true`; Excluded study remains isolated.
- Quarantined the `Math_000` Taste-compilation probe after identifying its
  multi-object-tracking overlap with that reserved validation direction. No
  autonomous agent or GPU run occurred; the partial response is retained as
  inadmissible operational evidence and cannot be resumed, retried, or claimed.
- Added first-class admission for preregistered external formal studies. V7 is
  now the selected 20-cell project evaluation; the lifecycle remains explicitly
  blocked at `external-formal-result-unregistered` until all result bytes arrive.
  Result admission independently replays paired statistics and verifies exact
  arm, score, overlay, audit, deferred-project, and Excluded study boundaries.
- Added a compact conditional Taste compiler that turns source evidence into
  trigger/blocker-bound actions, explicit support/failure branches, and native
  abstention instead of an unconditional plan. Its development packet is 6,468
  bytes and the only provider repair renames one malformed key without changing
  a semantic value.
- Froze a new matched ResearchClawBench confirmation on all untouched `_002`
  tasks. The launcher now selects its compiler from the protocol and validates
  treatment identity, overlay size, hashes, hidden-target status, absence of an
  unconditional recommendation, and native fallback before any arm can run.
- Preserved the V4 launch's zero-consumption import failure and amended the
  runtime bundle with its two transitive compiler modules. No provider call,
  token, trajectory, or score occurred before this deployment-only repair.
- Made conditional Taste generation evidence-safe: every live response is now
  written before schema admission can fail. Formal V4 is terminal before agent
  execution after one accepted packet and nine unpersisted length rejections;
  V5 keeps the 7 KB treatment ceiling, widens only field containers, and can
  migrate an accepted response without recalling the provider or editing it.
- Added `compact-lossless-v1` for conditional Taste packets. It preserves all
  model-produced semantic fields while removing repeated Markdown labels; the
  ten V5 responses render at 5,440–6,903 bytes and can be migrated into one V6
  formal identity without new compiler calls or task-conditional edits.
- Added an infrastructure-only V7 resume after V6 exhausted `/home`: eight
  valid V6 arms are reused only after receipt/score hash verification, partial
  workspaces remain immutable, and exactly twelve missing arms are rerun behind
  a 40 GB free-space gate. Remote V2 duplicates were removed only after its
  local 100 MB evidence archive passed the registered SHA and tar-read check.
- Added an offline projection path for frozen ResearchClawBench leaderboard
  bytes. The `_002` context includes all 14 non-ResearchHarness agents with ten
  complete task scores and remains explicitly non-causal.
- Added a post-run cohort audit that verifies extended pair parity, official
  judge identity, score and packet hashes, conditional-treatment limits, and
  every hash-bound V6 arm reused by V7 without changing the frozen analysis.
- Added a hash-bound compact projection for long interactive trajectory receipts
  used by activation attribution reviewers. The complete raw receipt is still
  rehashed before projection, while the reviewer sees the exact target turn,
  its successor rationale, a bounded observation summary, and the terminal
  outcome rather than unrelated turns and repeated arrays. This keeps the
  remaining Qwen3-VL-4B/8B zero-retry reviews within their 32K context window;
  the first over-context failure remains terminal and is not retried.
- Deterministically bind a missing `review_packet_sha256` from the immutable
  reviewer input after generation. The original response remains unchanged and
  hash-retained, semantic verdict fields are never repaired, and any model-
  supplied mismatching identity still fails closed. This prevents an exact-hash
  copy task from masquerading as Scientific Taste review capability.
- Added a resume-safe Track-A abstraction campaign runner. It replaces the
  manual per-invocation loop with one batch command, executes only missing
  frozen model-node identities behind `--allow-live`, never retries terminal
  accepted/rejected/failed/planned evidence, retains exact token/cost totals,
  and automatically prepares the independent AI-review bridge after a closed
  nonempty batch. Its default mode cannot create a provider call or a
  replacement sample, although it may materialize the deterministic local
  review bridge for an already closed batch.
- Added the approval-to-E2 activation operator. One command now journals every
  one-use task and review permit plus every hash-chained state, resumes completed
  task evidence without another provider call, recovers sealed state outputs
  after an interrupted rename, and deterministically closes a valid zero-candidate
  cohort without fabricating reviews. A finalized, support-ready activation now
  compiles an immutable E2 successor that binds policy v7, readiness, a
  successor-ID state probe, and the exact E2-v5 activation basis. The acyclic
  basis avoids a manifest self-hash while leaving API/GPU/benchmark execution
  behind a separate owner approval. Abrupt termination inside an unfinished
  local generation remains fail-closed and is never silently retried.
- Made adaptive-allocation activation an executable no-run project contract.
  The new inspector verifies the exact predecessor policy/readiness, all nine
  NewtonBench task and canonical source-group identities, clean pinned checkout,
  model/reviewer configs, and aggregate resource arithmetic without touching a
  backend. Interactive development protocol v1.1 now enforces the preregistered
  one-candidate-per-task rule: the earliest actually executed non-STOP decision
  after retained feedback is selected independently of score or credit, then
  projected to action-local scientific credit when a successor update exists.
  A hash-bound initial campaign state provides restart-safe task order while
  retaining zero execution authority before owner approval. Exact approval can
  now be bound into a separate sequence-1 `ready` state without loading a model
  or launching a task; mismatched plans, approvals, populations, or resource
  ceilings fail closed, and formal-effect authority remains false. The
  successor plan also freezes the current Idea revision and scientific-contract
  hash. One-use task permits now advance a restart-safe state chain, account
  terminal calls/tokens/disk, retain zero-candidate failures, and refuse reruns;
  an issued task can be executed through one approval-bound live wrapper. Once
  the complete trajectory cohort terminates, candidate-bound review permits
  drive two independent attribution reviews, deterministic admission, two
  outcome-blind decision-family reviews, and immutable terminal accounting.
  The dedicated Qwen3-VL-4B/8B configs use zero retries, so the disclosed
  36-generation ceiling cannot silently expand to 72. Review rejection,
  disagreement, or runtime failure is retained without replacement, while only
  a complete runtime-bound four-review chain becomes policy-refresh input. A
  deterministic finalizer now merges eligible activation episodes into the
  prior corpus, fits policy v7 at the unchanged support threshold, and runs the
  exact target-domain five-state manipulation probe only for a support-ready
  adaptive head; failed readiness or probing stops before E2 execution.
- Closed the missing causal-treatment gate in E2. Schema 1.1 now binds the
  exact family-conditioned policy, readiness report, adaptive-allocation head,
  source-group exclusions, and outcome-blind H4 state-probe evidence before a
  Native/Base development pair can execute. E2 v5 truthfully reports policy v6
  as identity-closed but behaviorally inactive instead of treating a weight-one
  arm as learned Taste. A fixed nine-task NewtonBench activation cohort and its
  81-call/1,080,000-token API plus eight-GPU-hour local-review ceilings are
  frozen but not authorized or executed; the support threshold remains 3.
- Closed the E2 execution/admission identity boundary before launch. The v7/v3
  plan is retained as a zero-execution failure because its campaign command and
  result-admission command named different evaluation IDs. Program v8 and E2 v4
  now bind the same evaluation identity end to end plus an exact per-block
  Qwen3.8-Max ceiling of eight calls, 193,536 tokens, USD 1, and zero retries.
  The new controller has replayed only existing content-hashed evidence and is
  stopped at `development-execution`; no benchmark, API, GPU, or hidden-score
  work was launched by the repair.
- Completed the one-shot successor B0 model-role gate without selective reruns.
  Qwen3.8-Max passed four research and four code requests, GLM-5.3-Flash passed
  two generator-independent judge requests, and the frozen MiniLM and
  Qwen3-VL-8B checkpoints each passed two local requests. The 14-request gate
  used 19,688 API tokens and USD 0.060684, remains engineering-only, and now
  binds exact identities, profiles, budgets, and receipts into the E2 handoff.
- Advanced the self-development program from task acquisition through a
  prospective three-candidate Idea lock and frozen experiment plan. The E2 v4
  handoff now verifies the actual conformance selection instead of accepting a
  declarative "verified" flag, and stops at `development-execution` pending the
  separately disclosed two-arm MLRC development run.
- Made byte-bound local role campaigns resumable when an exact frozen model
  path becomes visible after planning. The runtime rechecks only the dynamic
  path-visibility blocker, then hashes the checkpoint; scientific inputs,
  identities, case bytes, budgets, and all other blockers remain immutable.
- Corrected lifecycle Taste learning to preserve the sign of admitted causal
  credit. The v2 estimator treats beneficial credit as a pairwise win and
  harmful credit as a loss, rejects mixed-sign admissions, and aggregates both
  against the same semantic action features. Re-fitting the frozen corpus now
  gives STOP 0.5 win / 0.5 loss rather than rewarding both a successful and a
  failed NewtonBench termination.
- Completed a second source-disjoint T0 development trajectory on NewtonBench
  Fourier. Its five-turn, 21-experiment run was numerically close but failed the
  frozen exact-symbolic endpoint; two identical-packet local reviewers admitted
  harmful STOP credit and two outcome-blind reviewers assigned
  `scientific-value`. Corpus v4 and policy v6 retain the negative result and
  continue to abstain below the precommitted support threshold.
- Added content-addressed compact outcome projections for long Taste-review
  packets, provider-facing cross-field JSON Schema constraints, and bounded
  schema repair in the local Transformers backend. Runtime failures now archive
  the exception class plus a credential-redacted, hash-bound diagnostic while
  remaining compatible with v1.0 failure evidence.
- Implemented the first real T0 interactive-research runtime around the exact
  NewtonBench source: real environment interventions, isolated code analysis,
  hidden objective scoring, bounded provider-neutral agent decisions,
  immutable terminal receipts, and task-level Native/Base effects. Every Taste
  turn now carries a single-variable policy-weight contract in an audit envelope
  hidden from the research model. A scripted CPU integration completed the
  environment/code/submit/score chain; formal model execution remains unstarted.
- Completed, full-tree hashed, and project-bound the exact Qwen3 4B bases for
  Scientific Judge and Thinker in resource catalog v12. Four-checkpoint B0 now
  passes after final-channel separation; the retained Thinking-base failure at
  1024 tokens and success at 2048 make output envelopes explicitly role-specific.
- Separated SciTaste policy adaptation from the research workloads it executes.
  SciTaste remains one system with a frozen research-model backbone and an
  outcome-updated lifecycle controller; T0 training-free and T1 training-based
  describe the research workloads it runs, not separate SciTaste products.
  Neural Taste training remains an optional secondary mechanism study.
  Direct Scientific Judge/Thinker training remains an external mechanism
  reproduction, not a SciTaste mode.
- Registered the fixed-revision 4B Scientific Judge and Thinker checkpoints in
  shared compute catalog/project binding v11 alongside the completed Qwen3.5-9B
  robustness candidate. Both direct-neighbor models passed one real
  task-excluded Python 3.12/RTX 3090 load-and-generation B0 with zero formal
  rows read; receipts retain environment failures and forbid interpreting the
  result as benchmark or end-to-end evidence.
- Expanded the related-work-first model universe to include the released 30B
  Scientific Judge and Thinker checkpoints plus their exact architecture/scale
  Qwen3 bases even though those weights are not locally present. The direct
  neighbor program now treats 4B as minimum reproduction and 30B as a
  conditional scale-by-Taste-training robustness test, so available inventory
  cannot silently narrow the scientific comparison.
- Added a remote Python 3.12 development GPU environment with the exact
  Transformers 4.57.6 stack required by the direct-neighbor Qwen3 checkpoints,
  replacing neither the formal environment lock nor any benchmark execution.
- Acquired only the 15.3 MB SciJudgeBench evaluation splits needed for
  in-domain, temporal-OOD, and ICLR-review-metric reproduction, leaving the
  3.88 GB training split undownloaded. Added a direct-neighbor experiment
  extension that forbids pooling its impact/ideation tasks with lifecycle or
  downstream-progress evidence.
- Completed and full-tree-hashed the fixed-revision remote Qwen3.5-9B candidate
  after downloading its missing 3.35 GB. Registered all file hashes and the
  checkpoint resource while retaining zero model loads/GPU jobs and no formal
  selection authority.
- Added a typed, source-bound ICLR 2027 model candidate catalog that derives
  role-specific candidates from the accepted Idea, the two direct Scientific
  Taste neighbors, and recent AutoResearch conventions before considering API
  or checkpoint availability. Bound it into the E2 prelaunch inspector so
  inventory-only candidate pools no longer close the model-selection boundary.

- Added the related-work-driven ICLR 2027 program v7 and selected its immutable
  project-owned run as the self-development authority. Candidate model classes
  now derive from the frozen Idea, recent neighboring AutoResearch methods, and
  benchmark conventions before local/API availability; existing assets only
  optimize cost after scientific equivalence. The program separates scientific
  agents, independent review/adjudication, embeddings, and benchmark task
  models, keeps 2B/4B Qwen variants as lower bounds, requires actual experiment
  execution and review-routed revision for completion, and records exact
  per-track resource disclosures before launch.
- Executed the initial 14-request task-excluded B0 role campaign:
  GLM-5.3-Flash research and code, local Qwen3-VL-8B task execution, and local
  MiniLM retrieval passed; Qwen3.8-Max failed the frozen judge reproducibility
  gate. That incomplete campaign is retained and explicitly superseded by the
  independent-judge successor described above rather than selectively rerun.
- Added the capability-driven ICLR 2027 AutoResearch program v4 and made it the
  default for new project-program initialization. The controller preserves v3
  replay while v4 rejects partial research workflows, requires the full
  task/reference/Taste/idea/experiment/hidden-score/evidence/paper/review/revision
  chain, and keeps the objective E2 route as title authority. Model assignment
  is role-specific and task-excluded, the registered local and remote inventory
  is a candidate floor rather than a design constraint, individual task-fit
  downloads up to the owner-authorized 10 GiB boundary can expand the pool, and
  Qwen3-VL-2B is explicitly limited to a low-cost lower bound rather than a
  headline default.
- Added a project-owned complete AutoResearch controller for the ICLR 2027
  program. Its 17 hash-chained states span acquisition through hidden scoring,
  evidence-linked paper construction, independent dual-AI review, conditional
  adjudication, review-driven revision, and final package freeze. Planning never
  grants API/GPU/download/external-system authority, while model selection,
  hidden scoring, evidence admission, and review closure replay typed native
  validators rather than accepting arbitrary files.
- Added MLR-Bench and EXP-Bench lifecycle task bridges. Existing acquired bytes
  now compile into separate agent-visible task packages and scorer-only
  boundaries: the current MLR package is explicitly ten-brief development-only,
  and EXP-Bench preserves 461 tasks in 51 paper groups without exposing expected
  outcomes. Both remain blocked from formal admission until runtime, license,
  split, and scorer requirements are satisfied.
- Added task-excluded, multi-role model conformance and evidence-only selection.
  A no-run B0 suite considers registered API models and local multi-size models
  independently for research, code, judge, embedding, and task-training roles.
  Frozen schema/tool adherence, success, context, latency/cost,
  reproducibility, and task-fit criteria compile only validator-parsed executor
  receipts plus byte-bound case manifests and case-level results into
  controller-ready exact identity/profile/budget/evidence bindings. Inventory
  presence never selects a model, formal/heldout material is rejected,
  generator/judge identity conflicts are non-headline, and embedding/task
  models are selected per corpus or benchmark/task-family scope.
  A project-owned byte-bound B0 successor now materializes seven source-disjoint
  development cases and 46 exact request packages. It distinguishes prepared
  requests from launch-ready execution: runtime/profile hashes and immutable
  local checkpoint identities are still required, and the missing embedding
  dispatcher remains an explicit blocker.
- Replaced prospective decision capture authority with a backward-compatible
  two-phase v2 chain. The first command locks an outcome-free state, complete
  non-duplicate action menu, selection, rationale, timestamp, immutable decision
  record, and append-only log line before execution. A separate command can only
  attach a strictly later executor outcome and hashed outcome evidence, producing
  a completed projection without rewriting the predecision bytes. SciTasteBench
  now leaves every legacy one-phase capture pending as
  `legacy-temporal-unverified`; only a complete v2 chain can become eligible.
- Added a label-isolated MLRC Perception runtime. It binds the fixed upstream
  commit and existing materialized views, builds a metadata-only held-out
  inference projection, freezes exact prediction bytes before a separate
  scorer-owned label process, and fail-closes malformed scores. The standalone
  mAP scorer matches fixed-upstream `ANETdetection` on a 63-label parity fixture
  within `1e-15`; a content-hashed Python 3.12 overlay imports the real task and
  executes compiled NMS on CPU without a model, GPU job, API call, or benchmark
  claim.
- Added prospective SciTasteBench decision-episode cohort ingress. It reuses the
  existing frozen trajectory/capture/outcome/episode/admission chain, verifies
  predecision alternatives and selections against exact decision-log bytes,
  preserves attribution uncertainty, and quarantines or leaves incomplete sources
  pending instead of fabricating labels. Cohort materialization enforces evidence-
  tier/split/role group isolation, keeps self-development outside external-validity
  evidence, publishes outcome-hidden target projections plus a scoring-only label
  vault, and records all operational review as AI/nonhuman. An H4 research-loop
  hook binds its pre-patch state/action and later receipts while refusing to treat
  post-run development scores as predecision alternatives or delayed outcomes.
- Added no-call Track-A token-manifest materialization from the pinned official
  GLM-5.3-Flash tokenizer. It validates all local asset sizes and hashes, uses
  `PreTrainedTokenizerFast` without remote code, applies the fixed chat-template
  arguments to every eligible arm, and atomically records complete token-ID and
  request-identity traces. The v2 schema loads historical v1 manifests while
  explicitly limiting local-template equivalence to the natural pilot; provider
  usage receipts remain authoritative for observed API tokens.
- Added the executable Track-A three-arm decision lane and its AI-only review
  bridge. A no-call compiler binds the coverage-aware suite subset, exact
  tokenizer traces, one model/parameter profile, and hard per-call/aggregate
  call, token, cost, byte, and latency ceilings. Live execution requires two
  opt-ins, makes every eligible call once with zero retries, persists exact HTTP
  bodies, raw responses, receipts, usage, cost, and hashes, and treats any
  failure as terminal without replacement sampling. A successful complete
  eligible subset can then be blinded into the established two-primary,
  disputed-only-adjudicator AI preference panel while reporting planned,
  eligible, and executed counts separately and making no human-validity claim.
- Added a no-call Track-A H1/H2 AI blind-preference adapter. It projects the
  existing public condition-hidden study into two provider-distinct primary
  request packs with the exact study-bound decision context, validates raw JSON
  against model/request execution receipts,
  self-hashes every normalized row, locks both panels without opening private
  condition evidence, and emits a third-model request only for disputed blocks.
  Every artifact declares `reviewer_kind=ai`, `not_human_review=true`, and no
  human validity, identity, qualification, or consent claim.
- Completed its execution and analysis lane: two OpenAI-compatible primaries
  run once each under pre-reserved call/token/cost ceilings, secrets resolve
  only from named environment variables, exact HTTP bodies and usage/cost
  derivations remain hash-bound, and failures never retry. The third identity
  can run online or emit a non-authorizing local request, after which exact
  disputed-only responses lock one final AI result per block. Only then may a
  committed private condition map open for a descriptively labelled
  `ai-only-paired-preference` H1/H2 result, never a human/expert endpoint.
- Recorded prospective segmentation v7 as consumed after its second provider
  contact rejected two unknown fields whose values were both `null`. This is a
  strict adapter-contract failure, not evidence about model quality or Taste
  effectiveness. Future protocols may jointly enable a rubric-declared adapter
  that ignores and receipts only unknown null-valued fields; unknown non-null
  fields remain strict errors. V7 is never retried, and the deadline-critical
  path now returns to the Track-A H1/H2 pilot.
- Ran the frozen v6 GLM-5.3-Flash decision-segmentation calibration until its
  preregistered fail-closed policy stopped at request four: one valid response
  selected a shared context range overlapping its own decision trigger. The
  consumed-sample registry now records that immutable failure. V7 uses twenty
  new source groups, retains own-trigger/context overlap exactly with an
  explicit normalized marker, keeps text reconstruction deterministic, and
  leaves ten ARIES plus thirty F1000 groups untouched for independent
  validation. No failed sample or response is retried or repaired.
- Added source-group-disjoint validation-reserve acquisition for the AI-only
  SciTasteBench construction path. A second official F1000 XML transaction
  excludes all forty previously acquired works and yields forty new usable
  review/reply/revision groups; the parser now recognizes the publisher's
  historical CC-BY 3.0 IGO URI as well as CC-BY 3.0/4.0. A separately
  hash-approved ARIES reply acquisition and deterministic dev-split compiler
  now yields twenty additional public review/author-response groups, explicitly
  labelled as heuristic rather than human gold. Both populations produce
  outcome-blind AI-review packages while provider contact, admission, and paper
  effects remain closed.
- Added project-level continual Taste refresh. An explicit corpus manifest now
  binds every project-owned admission to its runtime-bound, outcome-blind AI
  decision-family assignment and rejects stale Idea revisions, formal-heldout
  episodes, non-project paths, symlinks, byte drift, or incomplete family
  coverage. A separate atomic refresh writes the canonical corpus, estimator
  config, family-conditioned policy, seven-family readiness report, and receipt.
  Policy application remains unauthorized until an actionable head has enough
  support, and formal effectiveness always remains a separate experiment.
- Added a bounded `qwen3-max` family-adjudicator profile for real splits between
  the GLM-5.3-Flash and Qwen3.8-Max primaries. A self-development split exercised
  the three-model path, and the resulting two-episode refresh exposed and fixed
  an activation bug: structural H4 eligibility can no longer bypass the policy's
  configured minimum feature support.
- Added first-class prospective natural-decision capture. A project can now
  persist an exact pre-decision state, multi-alternative decision, and immediate
  executor outcome only after its sampling plan was frozen and source run was
  registered. The immutable receipt binds project revision, Idea, source run,
  JSONL line, state snapshot, executor result, and all relevant content hashes;
  it explicitly creates no scientific-outcome label and authorizes no policy
  training while the delayed outcome is still unknown.
- Added the deterministic delayed-outcome join for prospective project
  trajectories. A self-hashed process-miner proposal binds the sampling plan,
  capture receipt, reconstruction inventory, exact decision/state bytes, and
  run-owned outcome evidence. Compilation produces only a quarantined Taste
  episode ready for the existing cross-model attribution panel; proposal and
  compilation perform no model call and cannot admit or update a policy.
- Extended attribution and outcome-blind decision-family review configs to
  accept an explicitly enabled, checkpoint-pinned local Transformers backend.
  The bundled Qwen3-VL-2B profile can serve as one disclosed AI panel member
  alongside a distinct live model, retaining zero API cost and local-generation
  provenance without weakening the distinct-model or nonhuman-review rules.
  The review-specific local config disables Qwen thinking tokens and bounds one
  response to 2,048 tokens after a real 8,192-token attempt exposed repetitive
  post-JSON generation; the rejected attempt remains in the project ledger.
- Added a distinct Bailian Qwen3.8-Max review profile so a strong second AI
  primary can complete attribution and decision-family panels when a DeepSeek
  credential is not bound. Provider, current model ID, 1M context envelope,
  pricing ceiling, invocation, raw response, and nonhuman-review status remain
  explicit rather than treating two calls to one model as independent.
- Tightened the outcome-blind family-review prompt after a real Qwen3.8-Max
  response selected the correct family but copied the Idea-binding digest into
  `packet_sha256`. Prompt v2 distinguishes all visible hash fields explicitly;
  the invalid v1 call remains rejected in the immutable ledger.
- Corrected family-policy CLI reporting so an observed decision family with no
  eligible or sufficiently supported training episode is no longer described
  as learned. The output now separates observed, training-eligible, and
  support-sufficient families and exposes `policy_effect_ready` explicitly.
- Added the missing production bridge from project-owned Taste episodes to a
  disclosed cross-model AI attribution panel. One shared, condition- and
  claim-blinded evidence packet can now produce provider-bound GLM-5.3-Flash and
  DeepSeek-V4-Flash runtime configs; accepted live/local ledger entries
  materialize the ten required prompt, input, raw-response, normalization,
  receipt, firewall, rubric, and sampling artifacts. A new CLI then admits two
  agreeing primary reviews under the central evidence-review authority while
  retaining `reviewer_kind=ai`, `not_human_review=true`, and
  `human_validity_claim_allowed=false`. No model call is hidden inside
  preparation, import, or admission.
- Added the corresponding outcome-blind decision-family bridge. The same GLM
  and DeepSeek panel now sees only pre-outcome decision fields and the fixed
  seven-family ontology; verified ledger imports retain episode, packet,
  provider, model, project-run, raw-response, and entry hashes. Unanimous
  primaries compile an assignment automatically, while a split requires one
  distinct adjudicator. Family panels may no longer reuse one model identity or
  mix runtime-bound and legacy records.
- Added a v6 Git-and-worktree-pinned behavioral preflight for the current
  six-condition native implementation at `83a2e77...`. Implementation evidence
  now covers every requirement locator plus the verifier itself and must match
  both the pinned source commit and the current worktree. The historical v4/v5
  proofs fail closed after implementation drift instead of being silently reused.
  The v6 local fixture re-attests all six routes with zero API, GPU, network, or
  real-task execution; matched/placebo corpus construction and the checkpoint run
  remain explicitly blocked.
- Added project-owned deadline work routing so an imminent venue milestone
  changes the Core priority queue instead of serving only as a countdown;
  noncritical feature polish and non-release verification are explicitly deferred.
- Added family-conditioned Scientific Taste. Seven explicit judgment families
  separate scientific value, epistemic discrimination, empirical diagnosticity,
  adaptive allocation, inferential discipline, transfer/correction, and
  scientific communication instead of pooling them into one score. Every
  episode-to-family assignment binds two independent AI reviews plus conditional
  adjudication and exact model, invocation, and raw-response identities. A
  deterministic CLI fits one uncertainty-aware lifecycle head per observed
  family; unobserved families and under-supported heads abstain. The controller
  records both the selected head and parent family-policy identity, while H4
  reproduction can require the adaptive-allocation head to reproduce from the
  complete assignment and episode population. Grounded Taste curation now also
  has a truthful dual-AI-reviewed tier alongside the human tier; AI evidence never
  sets `human_verified` or authorizes a human-validity claim. No API, GPU,
  benchmark, or held-out execution was performed.
- Added the native H4 lifecycle-policy execution path. A schema-1.1 adapter now
  requires an immutable protocol profile, passed outcome-blind state-probe report,
  AI-reviewed policy artifact, canonical source registry, task-specific guidance,
  exact task/scorer/split identities, current accepted Idea, clean repository
  identity, fixed model/prompt/policy, and both resource profiles before baseline
  execution. Every round uses deterministic intrinsic Taste to choose one fixed
  high-level action; a non-STOP action permits exactly one patch proposal and
  exposes no policy scores or operational request identifiers to the patch model.
  On/off arms retain identical static Full-SciTaste guidance and differ only by
  lifecycle-policy weight. Iterations form a self-hashed predecessor chain;
  development, held-out, adapter, and campaign-process failures close through a
  typed terminal receipt and remain in the intention-to-treat population under a
  task-specific registered bound. Task-seed-repetition pairs are retained inside
  the objective measurement set, primary-attempt failures cannot be selectively
  rerun, and the model budget reserves the full campaign before its first call.
  State-probe dispositions are recomputed from their observations and the native
  adapter deterministically replays the frozen seed, policy, controller, and
  probes before accepting a report. The public objective-analysis path now
  revalidates the exact H4 pair population and the complete arm-request, loop,
  frozen-candidate, held-out-request/receipt, measurement, terminal, and usage
  chain, so a caller cannot bypass these gates with a hand-built measurement set.
  Claim registration requires executable schema-1.2 recomputation whenever an
  H4 system appears, and conservative terminal usage must exactly equal the
  API/GPU cell authority derived before execution; measured terminal telemetry
  is checked against the loop, result record, per-call limits, and arm ceiling.
  A formal adapter can no longer trust a hand-assembled eligible policy: its
  complete AI-reviewed admission population is re-admitted from bound evidence
  and the lifecycle policy is refitted for exact equality. A schema-1.1 launch
  config additionally binds a self-hashed preparation manifest. The campaign
  replays that policy, the state probes, adapters, launchers, accepted Idea,
  cell population, source registry, objective contract, repository commit, and
  tracked tree before `_begin_or_resume`. The canonical launcher uses the frozen
  repository source under isolated Python, accepts only the registered API-key
  environment, and derives GPU count from the proposal. A registered formal run
  reserves the unique primary attempt. Once an arm is exposed, restart recovery
  either retains a verified checkpoint or reconstructs the complete arm from the
  frozen task, pristine workspace, resources, model, policy, and preparation,
  then records a conservative ITT failure; it never relaunches that treatment.
  Formal result sets bind the project run, campaign, launch config, and preparation
  and replay the chain at registration. Unrelated project-state revisions do not
  stale the scientific Idea identity; changed Idea record or artifact bytes still
  do. Independent reviews are recorded as AI reviews
  (`not_human_review=true`), never human evidence; no real API, GPU, benchmark, or
  held-out execution was authorized by this change.
- The first real prospective segmentation window failed closed after exactly
  two GLM-5.3-Flash requests: the identity sentinel passed, but segmenter A
  converted two curly-quote pairs to ASCII in a 33-span response. The frozen v2
  sample is now consumed and cannot be retried. Protocol v3 preselects a new
  disjoint 24-item sample and permits only an equal-length, one-codepoint
  typography map followed by a unique match and restoration from the original
  source slice; whitespace, hyphen, NFKC, insertion/deletion, and fuzzy repair
  remain forbidden. Raw provider strings and reconstruction offsets receive
  separate receipts. Successful calls and failed calls are persisted
  independently, and failed ledgers retain the failed sequence, request,
  response, HTTP status, and artifact hashes. These are AI pipeline controls,
  not human agreement or benchmark-validity evidence. The subsequent v3 run
  also failed closed after five real calls: A1/B1 and A2 passed, while B2
  removed source tokenization spaces and Markdown emphasis in three locator
  candidates, changes intentionally outside the typography map. Both samples
  are now recorded in a new immutable consumed-sample registry version. This
  rules out widening textual repair and motivates an evidence-unit selection
  contract in which the model never has to reproduce source bytes. A separate
  two-agent AI audit also discloses that v3's embedded protocol/freeze/pack
  timestamps incorrectly postdate provider contact; Git history preserves the
  actual pre-contact byte order, but v3 cannot use those YAML timestamps as
  preregistration evidence.
- Added a deterministic prospective atomic-decision calibration planner. It
  freezes a source-balanced 24-item ARIES/F1000 sample before model execution,
  excludes every record used by the retrospective pilot, and binds the exact
  campaign, scientific-item, exclusion-sample, seed, and selection hashes; a
  replay verifier rejects drift or overlap before normalization. The candidate
  GLM-5.3-Flash protocol specifies an input firewall, temporal identity
  window, request/token/cost ceilings, no-retry failure handling, overlap and
  family thresholds, a maximum adjudication rate, and zero residual-risk
  requirement. A separate receipt now binds the exact clean Git commit,
  protocol, sample, rubrics, provider resource, identity policy, planner module,
  and CLI before any provider request. It grants no provider, scale, admission,
  or formal-evidence authority until a bounded runner and authenticated receipts
  are separately accepted. A typed inspector now replays every sample binding,
  verifies frozen Git blobs, identity/resource files, thresholds, shard/request
  formulas, and budgets. A no-contact request-pack compiler emits eight
  source-balanced packets for two blinded segmenter slots using only anonymous
  IDs, abstract, and review text; explicit title, source, private, and delayed-
  outcome fields are absent from the packets. A separate fail-closed execution
  layer now validates a content-addressed authorization candidate, exact runner
  and Git blobs, full packet/rubric/provider bindings, conservative cost and
  token ceilings, and byte-identical persisted provider requests. It records a
  runner-owned input-firewall receipt instead of asking the model to claim it
  read hidden manifests. Inspection remains no-live and cannot itself authorize
  a call; a schema-1.1 protocol must first separate segmenter blinding from the
  disputed-only adjudicator boundary. The corresponding one-shot runner now
  brackets byte-identical A/B and disputed-only C requests with API identity
  sentinels, persists a replay-blocking ledger before every provider contact,
  rejects malformed identity, usage, item coverage, spans, or budget receipts
  without retry, and keeps post-adjudication scale authority false pending two
  independent AI audits. Official CNY token rates and the owner's separate USD
  liability cap are recorded without inventing a currency conversion.
- Added exact-span reconstruction for compound natural-source reviews. A model
  may propose multiple uniquely occurring verbatim decision spans, but every
  span is bound to the immutable scientific item, character offsets, one
  decision family, and an explicit residual-coverage risk; the resulting run is
  structurally unable to admit a source or create formal evidence. Two blind
  segmenters proposed 50 and 46 decisions from the same 12 sources; the
  conservative exact-span gate sent 10/12 items to a separately recorded third
  AI adjudicator, yielding 53 atomic proposals with no residual-risk flag. This
  demonstrates that whole reviewer reports must be segmented before scaling.
  Exact-span F1 is 0.396; a post-hoc descriptive 0.5-IoU overlap F1 is 0.833,
  with matched-span family agreement of 0.850. Distinct raw artifacts, bound rubrics, and an exact sample
  manifest are enforced, while retrospective sampling, unresolved model/runtime
  identity, and unverified network isolation explicitly block scale-out.
  The preceding fresh-agent source calibration reached 12/12 domain, 9/12
  family, 11/12 transferability, and only 3/12 exact five-dimensional agreement.
- Added a typed AI source-screening and calibration layer. Independent screens
  now bind invocation IDs, raw agent-output hashes, campaign policies, exact
  reviewer-visible files, and per-item content hashes while structurally
  forbidding human-review, admission, abstraction, adjudication, or formal-
  evidence authority. The historical 12-case screen was normalized and exposes
  its real 11/12 domain, 8/12 decision-family, 12/12 transferability, and 9/12
  exact-profile agreement together with unresolved model/runtime provenance.
  Release governance v2 makes attributable public sources, deidentified derived
  text, and controlled-internal use mutually exclusive. ARIES and F1000 remain
  internal-only until per-item rights or derived-release evidence is bound.
- Added a deterministic, content-bound source-review assignment layer for
  SciTasteBench. The complete 273-case ARIES/F1000 pool is balanced across eight
  scientific and two privacy reviewer slots while preserving two independent
  scientific judgments and one separate privacy judgment per item. Subset
  reviewer sessions can now be materialized without changing historical full-
  campaign session identities. The first real plan exposes 546 scientific and
  273 privacy assessments (54.6 estimated human hours) but grants no staffing,
  contact, model, API, GPU, experiment, or benchmark-admission authority. A
  fixed 12-case three-agent screen is retained only as process calibration: it
  shows decision-family disagreement and a public-attribution/privacy ambiguity,
  is explicitly non-human, and is ineligible for formal evidence.
- Extended the natural Scientific Taste source-review compiler from an
  F1000-only implementation to both registered source schemas. ARIES now has an
  executable outcome-blind scientific and separate privacy campaign over all
  196 candidates and 42 source groups; observed revisions and alignment labels
  remain hidden from scientific reviewers and cannot become quality gold. With
  F1000, the complete SciTasteBench construction pool now exposes 546 scientific
  and 273 privacy assessments before adjudication or abstraction. Preparation
  was projected to the self-development project without contacting reviewers or
  authorizing model, API, GPU, human-study, or experiment work.
- Realigned the ICLR lifecycle evidence program around three non-substitutable
  roles. SciTasteBench is the H1--H3 Scientific Taste instrument and now records
  its complete raw ARIES/F1000 pool of 273 candidates from 81 source groups while
  preserving zero formal admissions. MLRC-Bench is the primary H4 objective-task
  source with one exactly materialized development/held-out task; InnovatorBench
  is deferred on resource and upstream-identity defects. Agent Laboratory and
  DeepScientist remain the active accepted-method candidates, while
  AI-Researcher is reference-only under its unresolved code-license boundary.
  No API, GPU, scorer, environment, human-review, or experiment authority was
  opened by this design update.
- Added project-owned venue schedules and deadline-pressure inspection. An
  immutable schedule distinguishes authoritative venue guidance from calendar
  indexes, binds exact timezone-aware milestones, and computes the next required
  outcomes plus a deterministic `defer_noncritical_work` signal. External
  registration or submission is never inferred: completing a milestone requires
  an explicit owner attestation bound to a regular project-owned evidence file.
  The first tracked profile records the official ICLR 2027 abstract and paper
  deadlines, and the self-development project can now carry that schedule in its
  revisioned manifest for later generated-interface consumption.
- Added a project-aware trajectory reconstruction path for continual Scientific
  Taste. A content-bound sampling plan fixes the current Idea, source project,
  natural trajectory group, partition, decision log, and bounded state-search
  root before attribution review. Exact JSONL lines and content-addressed
  pre-decision states are reconstructed without treating executor status as a
  delayed scientific outcome. Prospective sources may proceed only to outcome
  follow-up; retrospective self-development logs remain audit-only. The CLI can
  freeze a plan and emit an immutable no-label inventory, while stale Idea
  revisions, unsafe paths, split leakage, and post-hoc prospective claims fail
  closed.
- Added the first outcome-calibrated lifecycle Scientific Taste policy path.
  Process outcomes and delayed Generation-as-Content interventions retain
  separate producer identities, bind exact alternatives and action features,
  and require two independent attribution reviews plus conditional adjudication
  before becoming immutable training episodes. A reproducible factorized Beta
  pairwise estimator now supports outcome-updated, no-update, success-only,
  failure-only, and shuffled-credit arms; exact Idea/domain/stage scope and
  uncertainty gates make it abstain outside support. The controller records the
  bound assessment and changes only feasible-action scores, never hard budgets.
  Episode schema 1.2 freezes source project/relationship, source group, and dataset
  partition before review; self-project evidence is development-only, formal
  held-out episodes can never enter a training configuration, repeated decisions
  from one trajectory share one unit of effective weight, and execution-only
  credit is excluded from the scientific policy by default. Policy schema 1.1
  records the effective source-group weight. Older episode and policy artifacts
  remain replayable, but episodes cannot train without the new bindings.
- Added a first-class, content-bound project Idea-revision ledger reader and
  registration path. A current revision now verifies its narrative and every
  declared input byte, exposes a stable method-development binding, and keeps
  experiment freeze and paper authority false while the Idea remains a candidate
  or lacks an independent novelty challenge. Added one shared quarantined
  `TasteEpisodeCandidate` contract for external precedents, internal Tool
  Intelligence outcomes, and Generation as Content interventions. Producer,
  evidence, delayed-outcome, credit, confounder, scope, transfer, and reversal
  identities are explicit; a changed Idea revision invalidates the candidate,
  and no producer may make it retrieval-eligible or update the policy.
- Added a native Scientific Taste mechanism estimand whose confirmatory claim is
  an exact three-edge graph rather than a Full-SciTaste-centered star: Full vs
  Base measures the complete system, matched abstracted Taste vs same-source Raw
  RAG measures representation, and matched vs source-disjoint mismatched Taste
  measures domain relation. Legacy native and external claims retain their
  common-candidate constraint, while downstream paired objective analysis can
  use each registered contrast's own candidate/comparator identities.
- Added a separate five-arm native confirmatory matrix for the paper's actual
  causal questions: Base, same-source Raw RAG, matched abstracted Taste,
  source-disjoint mismatched Taste, and Full SciTaste. Formal guidance schema
  1.1 embeds the exact token-accounted mechanism bundle, so Raw RAG and matched
  Taste must use identical source identities and all three reference arms must
  match source count, tokenizer, query, template, observed tokens, truncation,
  provenance, curation, and outcome policy. The original six-arm matrix remains
  available only for compatibility and optional component diagnostics.
- Added an unapproved Qwen3-VL-2B v12 native-mechanism prepilot proposal and a
  content-addressed objective-outcome contract. They freeze the intended
  two-task analysis while limiting the first future activation to the complete
  five-condition Perception feasibility block; no data, model, GPU, or
  experiment was activated.
- Added feasibility task-block activation and automatic native-objective
  closure. A blocked multi-task pilot may now execute only an owner-approved,
  complete task-by-condition block under a typed v1.6 proposal, while retaining
  `claim_authority=false`; arbitrary favorable cell subsets are rejected. The
  campaign runner converts scorer-owned native measurements into the generic
  objective schema and, once a complete claim-authorized matrix exists, runs
  the frozen task-clustered analysis and emits a completed result set. Both the
  execution ledger and derived analysis are restart-verifiable.
- Added an approval-gated dataset materialization transaction between safe
  archive acquisition and native experiment execution. It rebinds receipt,
  archive-safety, ingestion-license, task-spec, asset, member-count, and byte
  identities; atomically publishes disjoint development-only and scorer-only
  data views; rehashes every source ZIP; enforces declared flat member layouts;
  and emits `NativeExecutionProfile`-compatible tree hashes without installing an
  environment or invoking a model, GPU, scorer, or benchmark. The first real
  Perception mapping covers all nine acquired archives and is review-ready but
  remains unexecuted pending its own narrow owner approval.
- Added the first-party native benchmark campaign adapter and one-way held-out
  scorer. One authorized cell now binds its exact campaign, task, condition,
  guidance, model profile, development/held-out resource profiles, and owner
  approval; runs the autonomous development search; freezes the winning source
  and required checkpoint artifacts; opens hidden data only afterward; performs
  one scorer-owned test command with zero post-freeze model calls; and emits the
  raw held-out measurement, receipts, usage, and evidence index to the existing
  campaign runner. Perception carries only the winning development checkpoint,
  while Meta-learning modifies a scorer-local temporary method copy rather than
  the frozen source. This closes the engineering path but does not activate any
  currently blocked data, environment, GPU, API, or formal experiment authority.
- Added a development-only autonomous benchmark research controller. It runs a
  measured baseline, obtains a durable model-node propose/stop decision, admits
  and applies exact multi-file replacements, executes the isolated objective,
  adopts only directed improvements, and restores failed or regressing candidates.
  Every iteration, artifact, source transition, token/cost counter, and unverified
  executor attempt is retained while held-out execution remains false. The loop
  derives its project/plan/cell/system/task/resource/seed and owner-approval
  identity from an authorized campaign cell rather than caller labels. Native
  Base/Knowledge/Taste/Critics/Full/mismatched contexts are now compiled from one
  content-bound five-channel guidance set through the immutable six-arm matrix, so
  callers cannot casually vary extra prompt components between conditions.
- Added a bounded Bubblewrap development runner and objective-only MLRC-Bench
  entrypoint for real task cells. It uses pinned task-local runtimes, read-only
  source/data mounts, declared writable artifacts, no network or API secrets,
  exact source postconditions, objective-score markers, and measured GPU time.
  Multi-gigabyte resources are fully verified once per campaign and cells bind
  that receipt instead of repeating expensive hashes. The acquired tasks remain
  inactive until their data/runtime/scorer states and formal launch are approved.
- Added the first-party `benchmark-research-patch` node and controller-owned
  multi-file replacement transaction. A research turn can condition separately
  on Knowledge, Taste, critic, and development feedback, propose edits only for
  exact visible source, or stop when another experiment is unjustified.
  Deterministic admission binds predecessor bytes and rejects stale, invalid,
  out-of-surface, no-op, or oversized changes; accepted edits are applied with
  rollback and a self-hashed receipt, without granting experiment execution.
- Added content-bound runtime contracts for real multi-file benchmark tasks.
  The first Perception and Meta-learning MLRC-Bench specifications pin the
  upstream commit, model-visible code tree, editable surface, development and
  held-out commands, objective metric/baselines, and acquired archive/license
  evidence. Inspection is no-run; explicitly authorized materialization copies
  only bounded visible source, protects non-editable files, excludes held-out
  bytes, and records a portable self-hashed receipt. It neither extracts data nor
  installs environments nor grants model, benchmark, API, or GPU execution.
- Added project-owned execution for authorized `EvaluationCellPlan` campaigns.
  The new shell-free runner rehashes the registered proposal and resources,
  refuses blocked or unapproved evaluations before creating a run, enforces API
  and GPU cell budgets, checkpoints every real attempt, resumes verified
  successes without recomputation, and archives failed attempts before an
  explicitly requested retry. It emits a raw `EvaluationResultSet` for the
  existing objective-analysis or blind-review paths and cannot manufacture
  inference, reviews, or scientific-effect claims.
- Added the official F1000Research multidomain natural-source pilot. A bounded
  93-request, 11,944,836-byte transaction selected 20 exact version groups from
  each of the Ecology and Public Health publisher subjects; the de-identified
  compiler produced 77 natural review/response/revision episodes from 39 usable
  groups and projected them beside the ARIES population in the self-development
  project. Publisher subjects, recommendations, replies, revisions, and
  publication remain non-gold, with independent domain, quality, privacy,
  decision-family, and Taste-abstraction review still blocking benchmark
  admission. Tool Intelligence routed the reversible local compilation directly
  and kept only evidence-defining inline guards.
- Made flexible Generation as Content robust to bounded provider variance and
  real predecessor-sized feedback. The receiver removes only an exactly truthful
  redundant component echo, narrows visual focus to the selected candidate's
  evidence, and owns edit lineage while still rejecting unknown fields and
  uncited claims. The request byte ceiling now matches the existing 32,000-token
  input envelope, with output/cost/time/response limits unchanged. A live
  GLM-5.3-Flash self-use turn edited an exact prior page into a compact five-node
  multidomain decision flow; this is product dogfood, not scientific-effect or
  usability evidence.
- Added the first real natural review-to-revision Scientific Taste candidate
  population from the official ARIES release. The receipt-bound compiler excludes
  all 3,892 synthetic review rows, de-identifies 196 natural candidates across 42
  held-out paper groups, preserves 149 alignment agreements and 47 disagreements
  as non-gold provenance, and exposes the remaining domain, independent-quality,
  decision-family, and privacy gates. The project home and a new fixed-label Taste
  curation intent now surface these facts to the flexible model composer. The
  model-visible progress projection retains exact leaf counts instead of erasing
  them at the depth bound. A live GLM-5.3-Flash conversation generated the
  evidence-cited curation graph and edited it from feedback into parallel quality
  and privacy paths without executing or admitting a benchmark. Program revisions
  now ask the model only for semantic planning fields; the receiver injects dossier
  and no-authority invariants. Explicit per-change-kind contracts separate
  within-stage decision clarification from full gate reordering, and content-free
  rejection codes identify malformed fields, identifiers, resources, routes, or
  stage orders without exposing model output. The repaired live path produced a
  pending, unapplied `clarify_stage_decision` proposal for the current Taste gate.
- Made flexible Generation as Content reachable for every unresolved free-form
  project question, rather than only questions containing no known keywords.
  Deterministic intent recognition remains the zero-cost fast path; ambiguous or
  unmatched questions may now use the configured bounded classifier and retain
  the original clarification reason if that classifier is unavailable. The
  composition model now returns only semantic layout choices and cited content,
  while the trusted receiver injects project, snapshot, intent, and catalog
  identities. This removed a brittle integrity-metadata copying task without
  weakening admission. A live GLM-5.3-Flash conversation generated a project
  workspace and revised it from user feedback; this is engineering acceptance,
  not scientific-effect evidence. The browser leads with compact findings and
  recommendations and collapses the longer synthesis to avoid a vertical text
  wall.
- Made the compiled effective evidence program authoritative for the project
  home's current focus, state, next decision, and evidence references. A stale
  manifest focus is now used only when no registered evidence program exists,
  and the browser labels which source supplied the focus. This prevents the
  model-generated workspace and the SciTaste controller plane from presenting
  conflicting gates.
- Advanced the shared compute catalog and SciTaste project binding after a real
  GLM-5.3-Flash Generation as Content generation/edit interaction. The new
  authenticated observation binds the project conversation and provider-response
  hashes without retaining credentials or raw responses; only the Zhipu binding
  changes from pending to verified, and the record explicitly remains product
  availability evidence rather than formal experimental evidence.
- Added the first unchanged-core Agent Laboratory adapter preparation path. It
  binds a clean accepted-method Git commit, resource corpus, adapter contract,
  and one held-out MLR-Bench brief; copies only tracked regular source files;
  proves byte-identical YAML task translation; excludes credentials; and emits
  a self-hashed, failure-inclusive no-run workspace. A real `iclr2025_bi_align`
  brief was compiled against the pinned 35-file source tree. Dependency,
  credential, sandbox, provider-telemetry, and task-population gates remain
  explicit, so the preparation cannot impersonate a runnable adapter.
- Closed an experiment-identity gap before any new formal run. Prelaunch schema
  1.6 now binds the exact ICLR evidence program by file and semantic hash, checks
  that planned task resources and external methods remain within its selected
  scope, and gives adapter evidence an explicit semantic type. A static adapter
  contract or native preflight manifest remains a proposal even when its bytes
  and filename look like a report; only a parsed, ready report can support a
  verified system. External adapter preflight schema 1.1 additionally replays
  the exact preceding adapter contract, code-use gates, upstream commit, and
  resource corpus. These are intrinsic identity checks for costly experiments,
  not a generic preflight imposed on low-risk work.
- Made project resources configurable through the same model-authored
  Generation as Content loop as research planning. The project surface now shows
  compatible unbound catalog resources with explicit current, historical, and
  disabled lifecycle state; only a current entry can be attached to exactly one
  compatible project role after proposal, acceptance, publication, and a
  separate apply action. The predecessor binding and registry identity are
  retained, while credentials, probes, provider calls, workloads, and experiment
  authority remain outside the action. Tool Intelligence routes this reversible
  local membership/priority update directly with only intrinsic
  identity/hash/staleness/lifecycle guards. A real GLM-5.3-Flash project-surface
  generation also exposed and closed an undersized input envelope: the UI
  default is now 32,000 input tokens while its independently configured output
  and cost ceilings remain in force.
- Closed the gap between Generation as Content warm-cache labels and editable
  project conversations. A fresh cached model page can now become the immutable
  first turn of a new project-owned topic without another provider call; the
  server revalidates project/catalog/intent/generation/document/expiry identity,
  and later feedback uses the ordinary bounded model-edit path. The project home
  also adds a compact two-plane operating map showing model synthesis and user
  publication beside SciTaste's evidence gate, Tool Intelligence route, and
  project resource binding. Detailed experiment ledgers remain available in the
  evidence vault instead of dominating the default reading path.
- Tightened cost-sensitive Tool Intelligence so a sufficient targeted check is
  not expanded into a full preflight for a merely positive marginal gain. Full
  preflight now requires material incremental net value unless a critical or
  untrusted-code hard rule applies, and gray-zone model advice cannot add a
  negative-value check or select the lower-value of the targeted and full
  options. A model may still recommend the direct path when the semantic concern
  does not apply. Route cards visualize targeted versus deep-check net value and
  disclose whether semantic model advice is eligible.
- Qualified the real Agent Laboratory and DeepScientist source archives without
  extraction. Source-archive schema 1.1 now accepts only relative symbolic links
  that resolve directly to recorded regular files and supports a content-bound
  exclusion set for dangling package-manager links; absolute, root-escaping,
  chained, ancestor-conflicting, missing, or type-mismatched links still fail
  closed. The 83,023,421 acquired bytes produced a 128,923,245-byte tree
  manifest; four predeclared DeepScientist UI command links are excluded from
  any later extraction proposal. No archive was extracted, installed, imported,
  or executed.
- Connected every eligible Tool Intelligence gate route to a focused
  Generation as Content intervention. A route card now seeds editable user
  feedback and sends the exact stage and route hash to the model-planning
  service. The model receives the complete parallel route portfolio and must
  preserve the selected direct, targeted-check, full-verification, or owner
  boundary; stale routes and drafts that drift to another stage are rejected.
  This makes route selection actionable without running a check, provider call,
  or experiment from the project home.
- Added the first exact Generation as Content experiment-intervention bridge.
  The current project gate is rendered as a compact source-to-model-to-instrument
  action packet that binds the project/evidence-program revision, local
  Qwen3-VL-2B invocation configurations, project-owned RTX 3090/checkpoint
  bindings, token/time ceilings, Tool Intelligence route, and claim boundary.
  Browser authorization or rejection writes an immutable, 24-hour-bounded owner
  decision but never starts work. A separate CLI executor requires both the
  exact decision identity and an independent local-execution switch. It uses
  inline identity/schema/budget guards and intentionally performs no standalone
  preflight, API call, network access, or source upload.
- Added an explicitly authorized project-level model warm cache for Generation as
  Content. Selected fixed labels can reuse current model-authored layouts while
  free questions and feedback edits remain flexible. The cache binds provider,
  model, snapshot, intent fingerprints, TTL, and cumulative call/token/cost
  budgets; failures debit their full envelope. The browser labels fresh cached
  entries and otherwise falls back to on-demand generation. Tool Intelligence
  gates only the secret/network/paid warm pass, while local cache reads require
  no generic preflight.
- Routed the effective current experiment gate through cost-sensitive Tool
  Intelligence. The project home now distinguishes direct blocker resolution,
  targeted checks, full preflight, and immutable owner boundaries using declared
  policy priors and displays the chosen next control action. The route is
  self-hashed, project/dossier/program-bound, and never authorizes execution.
- Connected user-published Generation as Content planning to SciTaste's core
  evaluation plane. A neutral, self-hashed effective-program compiler can reorder
  only already eligible next gates or carry typed decision, risk, evidence, and
  resource guidance. The project home now derives its current phase from that
  effective order and exposes the base/effective order, compiler identity, and a
  Tool Intelligence direct-path decision. This read-only bridge cannot authorize
  an API call, GPU job, download, or experiment. Subsequent model edits use the
  same effective current stage and order shown on the project home.
- Qualified the complete acquired MLRC two-task archive set under the standing
  local-read policy. All 39 receipt-bound ZIPs were rehashed and all 178,325
  central-directory members were inspected without extraction; zero structural
  blockers were found across 4,167,482,153 declared expanded bytes. The result is
  now a project-owned run and appears on the Generation as Content project home.
  AWA per-image license coverage, task-layout materialization, baseline
  reproduction, held-out signal, ingestion, models, APIs, GPUs, and experiments
  remain separate unresolved gates.
- Added the first genuinely model-authored Generation as Content planning path.
  Project feedback is bound to the exact snapshot and ICLR dossier, constrained
  to registered stages, tracks, resource IDs, and resource roles, and cached as
  an immutable project-local proposal. Generated rationale may be flexible text,
  but the proposal cannot apply itself, remove blockers, authorize an external
  action, or execute work; an unavailable model produces no synthetic fallback.
  Cached proposals now survive reload, accept exact follow-up feedback as chained
  model edits, and support explicit immutable user acceptance or rejection. A
  separate user action publishes an accepted proposal as a self-hashed,
  predecessor-linked project planning run; the published version is displayed
  parallel to the scientific evidence program and automatically seeds the next
  model edit. Published resource choices first become project-view preferences;
  a further explicit user action can now compile them into a successor project
  resource binding. The binding update retains its predecessor, the model plan,
  exact user confirmation, registry identity, resulting priorities, and a
  project-owned receipt while leaving credentials, shared catalog, provider
  contact, probes, workloads, and experiment authority unchanged. Tool
  Intelligence records a direct route for these cheap reversible local writes
  rather than adding a generic preflight.
  The project home now also projects the exact secret-free API/GPU/checkpoint
  portfolio, access-presence state, and registry provenance, with configuration
  requests routed back through the same proposal boundary.
- Added cost-sensitive verification routing to Tool Intelligence and connected it
  to the native Full Workflow hotspot. Reversible low-loss work can take the
  direct path, a positive expected-value probe selects only a targeted check,
  and critical or untrusted work selects full preflight. Irreversible, paid,
  secret-bearing, or externally mutating work retains deterministic owner gates;
  a model may resolve only an explicitly declared semantic gray zone and receives
  no execution authority. Owner-gated Full Workflow actions are deferred before
  any model/tool request, while low-risk local planning decisions take the direct
  path after their necessary hash/staleness check.
- Made the project-owned ICLR evidence program the first content block on the
  Generation as Content project home. A registered no-run dossier is collapsed
  into seven phases, three separately scoped claim tracks, the current decision
  gate, exact blocker/action boundaries, and evidence links; it reports 3/16
  gates complete and never converts 18 designed prepilot cells into results.
  Phase exploration returns to the model-assisted conversation composer so a
  user can discuss or propose a revision without silently authorizing execution.
- Added a no-upload structured local-model path for title-critical Scientific
  Reference Quality. Local Transformers calls share the hosted prompt and
  deterministic verifier but require a separate profile permission, backend
  capability, and caller `--allow-local`; malformed JSON attempts remain in the
  ledger and cannot become accepted proposals. The first AAAR plan binds two
  deterministic stress records, exact tokenizer counts, the verified local
  Qwen3-VL-2B checkpoint, and a one-RTX-3090/one-hour ceiling. Tokenization ran,
  and the bounded Python 3.12 dependency transaction installed PyTorch
  2.5.1+cu124 and Accelerate 1.15.0; model loading, GPU generation, APIs,
  uploads, human reviews, source admission, and effectiveness claims remain
  absent.
- Reconciled the local Qwen3-VL-2B inventory without rewriting history. A full
  second hash confirms the unchanged 12-file payload at 4,266,648,961 bytes;
  the prior total included the 4,096-byte root directory entry. Compute catalog
  and self-development binding v8 now carry the corrected regular-file
  convention, import-verified local generation stack, and bounded Reference
  Quality calibration role.
- Replaced repeated per-file read coordination with a project-scoped standing
  local-resource read policy while preserving receipt/hash, bounds, path,
  no-execution, no-upload, and no-model-call controls. The real 16-record AAAR
  pilot now passes bounded JSON and embedded-identity audit and materializes as
  16 opaque prestige-blind Reference Quality inputs. The projector strips
  explicit authors, titles, record IDs, venues, locators, acknowledgments, and
  bibliographies while retaining problem context, annotated alternatives and
  reasons, and observed experiment evidence. This is real source processing;
  model/human quality judgments, admission, Taste abstraction, and effects are
  still absent.
- Corrected the ICLR campaign's post-acquisition priority. A tracked AAAR
  acquisition record now binds the frozen request, standing download policy,
  local approval, receipt, item count, byte count, and no-read boundary. The
  first unresolved stage is now the separately approved sixteen-record
  Scientific Taste source audit; secondary MLRC and external-adapter work no
  longer appears ahead of the paper's title-critical evidence path.
- Restored identity continuity between the current hosted-model inventory and
  the title-critical Scientific Taste path. A new immutable compute catalog,
  project binding, API identity protocol, and review activation move new work
  from the superseded `deepseek-flash` / `DeepSeek-V4.1-Flash` snapshot to the
  current official `deepseek-v4-flash` / `DeepSeek-V4-Flash` stratum. New
  content-addressed profiles expose that model for reference mining, reference
  quality, grounded Taste abstraction, and Taste deliberation without selecting
  a provider or authorizing a call; prior configs remain historical evidence.
- Added a behavioral implementation attestation for the six first-party native
  Taste conditions. One explicit local-only command runs the same four-stage
  deterministic fixture under every condition, verifies Knowledge routing,
  matched versus source-disjoint Taste routing, critic score evidence,
  Full/placebo single-factor isolation, and invariant integrity gates, then
  emits an immutable report. The attestation performs no real task, model, API,
  GPU, network, or formal experiment work and cannot substitute for corpus
  qualification or effectiveness evidence.
- Separated executable-task ZIP qualification from download authority. The
  acquired 39-asset MLRC package is now reflected as exact-but-unqualified in
  the campaign, and central-directory inspection requires a self-hashed
  request/approval/receipt-bound read approval plus an explicit local switch.
  Qualification still performs no extraction, ingestion, API/GPU work, or
  execution; the real task ZIPs remain unopened.
- Added a separately approved, no-extraction qualification boundary for pinned
  external-method source archives. A no-read plan replays exact acquisition and
  outer-byte identities; only a plan-hash approval plus explicit local switch
  may scan members. Path traversal, unsafe links/special files, sparse files,
  duplicate names, unsafe modes, root drift, expansion ceilings, and license-file
  drift fail closed, while a passing scan emits only a deterministic tree manifest.
- Extended the approval-gated acquisition path to stream bounded gzip source
  archives directly into its atomic staging transaction under the decimal-10-GB
  ceiling. The pinned Agent Laboratory and DeepScientist archives are now
  acquired with byte/hash receipts for later unchanged-core qualification; they
  remain unextracted, unread, uninstalled, and unexecuted.
- Added an executable post-review blind-opening boundary for SciTasteBench v3.
  `evaluation human-blind-open` reproduces the complete locked set from its two
  bound sessions and two browser submissions before it reads the private key or
  generation ledger, then emits an opening only after full treatment-generation
  replay establishes analysis readiness. Direct formal analysis repeats the
  collection replay, so valid source-file hashes cannot legitimize substituted
  review rows.
- Added an executable human endpoint for SciTasteBench v3. Each preassigned
  reviewer now receives a self-contained, condition-blind HTML workspace with
  the exact committed case context, side-by-side X/Y decisions, local draft
  recovery, keyboard/accessibility controls, explicit lock attestations, and a
  complete JSON export. `evaluation human-review-lock` verifies both exact
  assignment blocks and freezes a schema-1.1 review set that content-addresses
  the two sessions and submissions; formal analysis rejects legacy unbound
  review sets. No reviewer is recruited or contacted by these commands.
- Added the executable bridge from completed SciTasteBench v3 calls to blinded
  H1/H2 review. Recording rows now carry timezone-aware timestamps, while the
  offline `evaluation human-study-prepare` compiler requires the exact selected
  seed/order population and atomically emits opaque condition-free reviewer
  decisions, counterbalanced assignments, a public schema-1.2 commitment, and
  private traces, blind key, and generation ledger. Missing, duplicate, foreign,
  untimestamped, and mixed-model recordings fail without invoking a provider or
  contacting a reviewer.
- Closed the formal H1/H2 reviewer-output identity gap. Human-study schema 1.2
  now precommits the exact formal SciTasteBench v3 suite, typed treatment
  manifest, and a private self-hashed generation ledger. Post-lock blind opening
  replays every case, condition request, treatment receipt, model/runtime
  identity, execution trace, and reviewer-visible output before analysis; legacy
  schema 1.1 remains readable but cannot enter the formal title gate. The
  inspection path also computes the study identity once, avoiding quadratic
  overhead at the 120-source-group formal scale.
- Closed the SciTasteBench v3 treatment-manifest gap. H1/H2 curation now requires
  a typed, self-hashed, exact-population manifest rather than any hash-matched
  file. Per-arm construction receipts bind rendered contexts, ordered source and
  protocol artifacts, and token sequences; inspection replays source-projection
  identities, matched/mismatched Taste corpus provenance, formal curation and
  pair status, and exact token traces before requiring complete context equality
  with the curation package. The new `benchmark treatment-status` command performs
  this local no-run qualification without authorizing content acquisition,
  model/API/GPU use, reviewers, or experiments.
- Closed H0 source-arm identity continuity from deterministic selection to
  model-visible source bytes. A pre-selection CLI now hashes the complete common
  representation protocol; schema-1.1 projection binds that hash, the exact
  source-admission artifact, and both frozen quality/prestige lists. The projector
  materializes the arm union once, preserves natural overlap in separate ledgers,
  and retains quality-rejected prestige sources only with independently verified
  audit, rights, and isolation evidence. Approval remains local bounded projection
  authority and grants no model, reviewer, GPU, API, or experiment use.
- Added an executable H0 source-selection comparator for the title-critical
  Scientific Reference Quality claim. One complete, hash-bound mining pool now
  feeds a content-grounded quality selector and a type-separated prestige
  selector using frozen age-normalized citations; source count,
  decision-pattern × evidence-role × domain strata, source-group uniqueness, downstream
  protocol identities, and context budgets are matched exactly. Natural overlap
  and every unselected candidate remain visible. Planning, exact approval,
  deterministic freeze, and replay are distinct CLI gates and grant no source
  read, model, human, GPU, or experiment authority. Generation-as-Content
  collapses each comparison to a compact project card with its next decision.
- Closed the formal objective-task identity gap between powered benchmark
  allocation and result admission. Prelaunch schema 1.5 requires the replayed
  allocation report and semantic task-set hash, exact ordered task/source-group
  identities, and identical lane populations; cell-plan schema 1.3 carries both
  bindings into its own hash. Formal objective proposals backed only by a policy
  document, allocation implementation drift, and task/source/lane substitutions
  now fail before launch, while legacy pilot proposal hashes remain stable.
- Added the executable audit-to-screen bridge for benchmark metadata. A no-read
  plan binds the exact approved request, receipt, passing structure audit,
  pre-inspection scientific scope, exact source revisions and upstream paths,
  observed field allowlist, implementation, and output limits. Approved
  materialization retains the complete YAML-item or CSV-row population,
  preserves source-wide and per-record field gaps instead of dropping cases,
  treats formula-like values as inert data, and records that outcomes, models,
  and compute were not consulted; it cannot select tasks or authorize downstream
  execution.
- Added complete-population benchmark eligibility screening. Pre-content
  InnovatorBench and EXP-Bench rulebooks now cover every frozen scope exclusion,
  and a content-addressed decision package must contain exactly one decision for
  every projected record and every scientific eligibility rule. Missing evidence
  remains an exclusion or unresolved blocker, while capacity limits are confined
  to a later seeded allocation over eligible records. Screening cannot inspect
  outcomes or current model/compute inventory, select tasks, allocate resources,
  or authorize execution; Generation-as-Content exposes the resulting ledger and
  its next allocation gate without presenting a convenient subset as a benchmark.
- Added the powered allocation bridge from a complete eligibility ledger to an
  immutable formal task set. A count-only plan replays the exact screen and
  objective-H3 clustered-power evidence, precommits a seed and output, proves
  distinct source-group capacity across every non-empty stratum, and reveals no
  selected task identity. Only a separate exact approval can deterministically
  freeze the task set; the report preserves selected, unsampled-eligible,
  excluded, and blocked populations and still grants no asset, API, GPU, or
  experiment authority. Generation-as-Content collapses each scope to its
  strongest allocation state and exposes approval or prelaunch qualification as
  the next user decision.

- Corrected the current DeepSeek resource generation against the live official
  model table: catalog v5 and identity protocol v2 bind `deepseek-flash` /
  `DeepSeek-V4.1-Flash` and current peak pricing while retaining v4 as immutable
  history. The review activation remains non-authorizing and requires a fresh
  sentinel-bracketed conformance window before any experimental selection.
- Reconciled the already completed, owner-approved InnovatorBench and EXP-Bench
  acquisitions with the project ledger. Exact receipts cover 20 task YAML files
  and one metadata CSV; separate no-read audit plans now stop at explicit
  content-read approval instead of pretending the downloads are still pending.
- Added a project-level structured-metadata audit-plan bundle that replays the
  exact plans, download receipts, item inventories, byte ceilings, and current
  auditor identity without opening source content. Generation-as-Content now
  presents that bundle as the next scientific-data decision instead of leaving
  the acquired InnovatorBench and EXP-Bench resources behind a generic gate.

- Completed the first standing-policy-approved MLRC asset transaction: 39 frozen
  Google Drive/OpenML objects (3,761,168,137 bytes) were source-revalidated,
  streamed into an atomic destination, and independently rehashed with no
  mismatch. Real transfer failures tightened the downloader to compare HTTP
  dates at wire precision and strong ETags by opaque value without accepting
  weak validators. The receipt grants no archive inspection, extraction,
  ingestion, API, GPU, execution, or scientific-claim authority.

- Completed the real Scientific Reference mining path before content-quality
  assessment. A proposal-only node now produces short, anchored queries across
  direct, alternative, negative, failure, replication, and transfer families;
  a bounded credential-free OpenAlex/Crossref connector atomically freezes every
  metadata response. Cross-index identity conflicts, administrative records,
  weak metadata anchors, duplicate titles, and ungrounded domains cannot satisfy
  readiness. Offline replay binds the exact source receipt and performs zero
  network calls. The self-development v7 cohort covers all registered families
  and domains after retaining five failed selector diagnostics; venue and
  citation metadata still cannot affect priority, and no source-quality or
  effectiveness claim is granted. The final v7 replay receipt also binds the
  exact NEED, PROPOSAL, CONFIG, RUN, REPORT, request URL, and response files;
  earlier v2/v6 receipts remain verifiable under their original schema hashes.

- Added content-grounded Scientific Reference qualification before Taste
  abstraction. A prestige-blind proposal-only node evaluates evidential rigor,
  decision traceability, visible alternatives, failure boundaries, and transfer
  potential using exact source excerpts; every dimension must be strong. An
  accepted ledger compiles into a content-free receipt, while source-admission
  schema 1.1 separately requires two prestige- and model-blind human reviews.
  The ICLR program adds H0 against prestige-only selection from the same source
  pool, keeping H1 focused on abstraction at fixed admitted sources.

- Replaced direct top-ranked Taste use with an optional decision-grounded
  deliberation path. Broad lexical retrieval now freezes only a candidate pool;
  a proposal-only selector must ground applicability and failure judgments in
  current decision facts, align cases to live actions, keep sources disjoint,
  and preserve available action tension. Accepted live-ledger traces are bound
  into `ResearchDecision`, state or pool reuse fails closed, and the ICLR
  evidence program adds a same-pool H2b comparison against lexical retrieval.
  Separate GLM-5.3-Flash and DeepSeek-V4.1-Flash profiles grant no call authority.

- Replaced summary-like formal Taste construction with grounded contrastive
  distillation. A proposal must trace every decision-bearing element to exact
  source-projection excerpts, synthesize its principle across scientific-action
  and evidential roles, and state applicability, failure, counterfactual, and
  discarded-detail boundaries. Schema-1.2 dual-human curation preserves these
  fields in controller-visible Taste cases, while formal SciTasteBench v3 now
  rejects legacy curation tiers. Separate GLM-5.3-Flash and DeepSeek-V4.1-Flash
  profiles allow 32,768 output tokens without granting tool or execution authority.

- Added a pilot-bound clustered power planner for the H1/H2 and H3 title
  families. It powers held-out source groups or tasks, uses a conservative
  bootstrap upper dispersion bound and outcome-independent smallest effect of
  interest, plans joint power under a Bonferroni bound for the Holm family, and
  reports trajectory/reviewer cost separately. Seeds and repetitions cannot
  inflate sample size; ceiling violations remain explicit non-ready reports.

- Generation-as-Content now reconciles acquisition decisions by exact request
  hash: a post-download qualification supersedes the older pending gate in the
  active decision surface while retaining both immutable runs as provenance.
  This removes the misleading state where an acquired MLR-Bench cohort appeared
  simultaneously as “awaiting approval”; unrelated AAAR, InnovatorBench, and
  EXP-Bench requests remain individually reviewable.
- High-quality-source admission is now a machine-enforced bridge between the
  acquired-JSON audit and Taste abstraction. A frozen proposal must retain the
  complete audited population and bind independent rights, source-quality, and
  held-out/self-evidence isolation arguments. Exactly two conflict-cleared human
  quality reviews are required for each admitted source, curator self-review is
  forbidden, and rejected sources remain visible. Passing only opens a later
  projection proposal; no source body, model, recruitment, or experiment is
  touched or authorized.
- H1/H2 human endpoint collection now has an executable, non-authorizing
  boundary rather than only a prose protocol. Public reviewer packages exclude
  condition/model/provider identity, bind a precommitted private blind key, and
  require two distinct reviewers per case contrast. Reviews lock before
  unblinding; disagreements and cannot-assess missingness remain individual
  observations, and changed keys, incomplete assignments, mismatched output
  triplets, or premature opening fail closed. A focused CLI exposes readiness
  to unblind separately from readiness for preregistered analysis.
- The AAAR post-acquisition path is now frozen from receipt verification through
  bounded JSON audit, rights/quality/isolation admission, exact model projection,
  one-response abstraction, and dual-human source-fidelity review. It explicitly
  keeps content access separate from download approval and forbids silently
  substituting another model for GLM-5.3-Flash. A parallel ARIES metadata screen
  inventories exact public S3 object identities and isolates the same-connection
  identity-verification gap before any object body is requested.
- Acquired JSON is no longer inspected through an implicit local read. A new
  owner authorization binds an approved acquisition request, self-hashed
  receipt, exact item set, and structural ceilings without opening source files.
  The separately switched auditor then rehashes the inventory and reports field
  shapes, embedded paper identities, and unfollowed external locators. Duplicate
  keys, non-finite values, byte drift, symlinks, extra files, and structural
  limit violations fail closed; the report grants no projection or ingestion.
- The first core Scientific Taste source acquisition is now an exact,
  approval-ready request rather than a dataset name. It selects sixteen
  metadata-first AAAR experiment-design records whose original papers declare
  CC-BY-4.0, enriches five arXiv primary categories before inspecting source
  bodies, pins every URL to one dataset revision, caps the transaction at 3 MiB,
  and grants neither ingestion nor model, human, GPU, or experiment authority.
- The supported development and CI environment is now one CPython 3.12 line,
  with 3.12.14 selected by `.python-version` and CI and a checked-in Linux
  development/study constraints lock. The former duplicate 3.11 CI job and the
  repository's accidental cross-project 3.11 virtual environment are retired;
  historical experiment-runtime observations remain immutable evidence.
- Scientific Taste source abstraction now has a proposal-only model node whose
  exact source projection, policy, prompt, response, usage, and output are bound
  to a verified project-owned runtime ledger. Model-assisted candidates remain
  quarantined until two independent human reviews, and package inspection now
  distinguishes historical model calls from its own no-external-action status.
- Added a project-owned review follow-up design compiler. Explicit mappings bind
  every reviewer concern to the exact H1/H2/H3, accepted-system ecological, and
  experiment-integrity studies already registered in the ICLR evidence program;
  shared studies are deduplicated, the self-development process case is excluded
  from inference, and title changes remain an author decision. Published bundles
  copy and rehash the mapping and program, keep model/sample/compute decisions
  open, and authorize no download, API, GPU, human, or experiment activity.
- Generation-as-Content now overlays that exact no-run evidence response on the
  review DAG using compact hypothesis and resource summaries, with direct access
  to the immutable design instead of expanding the project home into prose.

### Added

- Reviewer feedback can now compile into a project-owned, self-hashed research
  iteration DAG spanning prose/claim work, evidence analysis, experiment design
  and approval-gated execution, method proposal and validation, obligation
  closure, paper revision, author response, and original-reviewer verification.
  Multi-report rounds require one cumulative hash-linked routing chain. The
  Generation-as-Content project home renders the admitted plan as compact
  horizontal lanes with interactive detail while preserving zero execution
  authority.

- SciTasteBench now has a backward-compatible v3 mechanism path with explicit
  same-source raw RAG, same-source abstracted Taste, and source-disjoint
  mismatched Taste arms. Per-case contracts bind source identity, held-out
  separation, frozen tokenizer evidence, exact token parity, provenance,
  curation, and outcome-information status. Registered H1/H2 comparisons are
  emitted directly; automatic expert-label agreement remains diagnostic when
  the preregistered endpoint requires a separate condition-blinded human review.
  An evidence-program alignment command fails closed on legacy-arm relabelling
  and grants no execution authority.

- An exact ICLR evidence-review package now binds every selected task-source and
  accepted-method proposal without granting external-action authority. Its first
  review covers 20 pinned InnovatorBench configuration files and one EXP-Bench
  metadata table under an 8 MiB ceiling, reuses the already acquired MLR-Bench
  inventory, and distinguishes proposal review, code-use viability, adapter
  implementation, and experiment readiness. AI-Researcher remains citable but
  code-use-blocked by the absent repository license.

- A machine-checkable ICLR 2027 evidence program now separates three
  title-critical hypotheses from mutable compute availability. It requires
  abstracted Taste versus same-source raw RAG, matched versus source-disjoint
  mismatched Taste, and Full SciTaste versus Native Base; assigns InnovatorBench,
  MLR-Bench, and EXP-Bench distinct objective-progress, full-lifecycle, and
  integrity roles; and keeps accepted external methods in a separate candidate
  set. The no-run CLI reports scientific coherence independently from
  acquisition, experiment, and owner-authorization blockers.

- The accepted AutoResearch resource corpus v9 adds pinned metadata for ICLR
  2026 DeepScientist and InnovatorBench. It records the current DeepScientist
  product/paper-equivalence and sandbox gaps, the 69.7-GB InnovatorBench archive
  pin and missing dataset-level license, and refuses to treat either publication
  acceptance or local resource availability as execution readiness.

- Shared compute catalog v3 now distinguishes the current official DeepSeek V4
  Flash identity from retained V4.1 history, refreshes GLM-5.3-Flash, records a
  verified read-only 8×RTX 3090 inventory, and represents host-scoped checkpoints
  without probing remote paths as local. A separate content-bound asset catalog
  records 18 local and eight remote assets while explicitly denying experiment
  selection authority; two Qwen3.5-4B replicas share one verified content hash
  and the incomplete remote 9B tree is blocked.

- The ICLR 2027 core experiment strategy now makes three title-critical tests
  explicit: abstracted Taste versus raw-source RAG, matched versus mismatched
  Taste, and Full SciTaste versus Native Base under one frozen frontier model.
  Existing hardware is excluded from scientific model selection, a second API
  provider is a non-pooled robustness slice, and external-system comparisons
  remain a separate model-confounded ecological estimand.

- A no-run matched/mismatched Scientific Taste corpus qualifier now binds
  source bytes and provenance, exercises production retrieval, checks all seven
  parity dimensions, and fails closed on held-out or cross-corpus contamination.

- The native Scientific Taste path now performs model-backed candidate
  concretization before fixed-candidate selection. The shared backend receives
  the condition-sensitive state, utility, Taste, and critic context but must
  cover every controller-owned executable template exactly once. Deterministic
  admission preserves action identity, type, cost, value, preconditions, tags,
  and protected parameters; only the bounded query of an existing `SEARCH`
  template may change execution semantics. Durable generation traces bind the
  request, context, template and admitted sets, rationales, safe overrides,
  provider/model identity, response hash, attempts, latency, and cumulative
  retry-token usage. The Qwen3-VL-2B policy enables the offline-tested path, but
  no checkpoint was loaded and no effectiveness claim is made.

- The native Scientific Taste controller now has an opt-in model-backed action
  policy for every non-trivial fixed-candidate decision. One pinned local
  Transformers backend is reused across the complete Full Workflow; hard budget
  feasibility closes the candidate set before the model call, while the declared
  utility assessments, matched or mismatched Taste precedents, and stage critics
  form condition-sensitive context. Durable decisions bind request/context and
  candidate-set hashes, returned model identity, response hash, attempts, latency,
  cache state, and token/cost telemetry. A Qwen3-VL-2B config and mutation-free dry
  run are available, but no checkpoint was loaded and no GPU/model experiment was
  executed. Candidate construction was subsequently closed only through the
  bounded template-concretization path above; formal corpus parity remains open.

- A v1 Git-object-based native-condition preflight separates static action-path
  proof from experiment readiness. It binds the exact Qwen workflow, six-condition
  matrix, backend, checkpoint, controller, workflow, and decision-schema bytes at
  source commit `ddcd3f8...`; verifies the shared fixed-candidate selection path;
  and initially failed closed on model candidate generation, real checkpoint
  execution, and seven explicit matched/placebo corpus-parity dimensions. The v2
  preflight now verifies bounded candidate generation while preserving the latter
  gates. Its CLI performs no
  download, API call, SSH, GPU/model execution, or experiment and can never grant
  launch authority.

- Prelaunch schema 1.4 now separates contrast reporting from headline
  inference. Native Full--Base and Full--mismatched-Taste contrasts are
  confirmatory, while Knowledge-only, Taste-only, and critics-only contrasts
  are mandatory mechanism diagnostics. Result assessment requires all five
  analyses but determines title eligibility from the two confirmation
  obligations only and reports both populations separately. The current no-run
  v10 proposal binds every native condition to the exact `5bbf716...` executable
  implementation and v2 candidate-generation/selection preflight; formal paired
  corpora, task assets, remote checkpoint, reviewers, and owner approval remain
  blocked.

- Native Scientific Taste conditions are now executable across the complete
  first-party workflow instead of existing only as prelaunch labels. A closed,
  hash-bound six-profile matrix isolates utility, Knowledge, matched/mismatched
  Taste retrieval, and stage-specific Taste critics while retaining evidence,
  writing, visual, budget, code-admission, and sandbox gates in every arm. All
  profiles have deterministic offline structural coverage; this fixture is not
  model-backed effectiveness evidence, and component-only arms cannot support
  marginal causal claims.

- Evaluation claims now cross a versioned, estimand-specific admission gate.
  Prelaunch schema 1.3 distinguishes native Taste causality, matched external
  superiority, and model-confounded best-native description; it binds the exact
  lane, complete contrast family, task floor, direction, minimum effect, and
  failure-as-outcome rule into every schema-1.2 cell plan. Result assessment
  keeps valid real failures in the intention-to-run population, blocks missing
  or invalid evidence and analysis drift, binds each primary contrast to every
  exact paired result-record hash and status, and prevents positive best-native
  outcomes from becoming causal or title evidence. Current no-run plans contain
  12 Qwen3-VL-2B native trajectories and six per-system API trajectories.

- The ICLR campaign dossier now supports per-system API identities and records
  DeepSeek V4.1 Flash, o3-mini, and GPT-4o-2024-08-06 without pretending they are
  one matched backbone. Its current 18 exact prepilot trajectories replace the
  historical 100-unit infeasible matrix as the active campaign view while
  retaining a separate design-only 120-case decision benchmark. A role-aware
  prelaunch critic removes false comparator/checkpoint blockers and treats
  sparse pilots as advisories but sparse formal designs as blockers.

- Large benchmark license decisions now use a content-bound policy instead of
  flattening layered rights into one scalar label. The first MLRC policy maps
  all 39 assets to nine obligation profiles under an explicit non-commercial
  academic scope. It preserves upstream CC-BY-4.0 for Perception materials,
  composes Meta-Album's CC-BY-NC-4.0 release boundary with source-specific
  duties, and models AWA as per-image licensing. The package is now ready for
  exact owner review while AWA ingestion remains blocked on two acquired-byte
  checks; the policy itself authorizes no download, ingestion, API, GPU, or
  execution.

- Large benchmark packages now have a separate post-approval streaming path.
  Owner authority binds the exact proposal, request, inventory, and no-network
  gate hashes; download additionally requires confirmed proposal/approval
  hashes and an explicit switch. The transport revalidates source identity on
  the body connection, enforces exact per-file and aggregate bytes, hashes while
  writing to atomic staging, and never overwrites a transaction. A subsequent
  no-extraction ZIP qualifier rehashes receipt bytes and rejects path escapes,
  symbolic links, encryption, duplicate members, suspicious compression, and
  expanded-byte excess. The current MLRC request remains unapproved, and
  implementation/testing performed no dataset, API, SSH, GPU, or model action.

- Shared resources now have a redacted local-access inspection boundary. A
  mode-`0600`, Git-ignored credential file can bind the catalog's DeepSeek,
  Zhipu, Bailian, and remote-GPU environment names, while `resource
  access-status` persists only bound/missing states. It rejects symlinks,
  permissive modes, duplicate or unscoped assignments and performs no API,
  SSH, GPU, model, reservation, or experiment action.

- A no-run executable-benchmark qualifier now binds the official MLRC-Bench
  code/data identities to the shared API/GPU catalog, preserves all seven
  accepted tasks, selects four published 16-GB tasks, and excludes three
  published 48-GB tasks from the 24-GB-per-device RTX 3090 hosts. It validates
  the Base/Full/mismatched-Taste arithmetic and 192-GPU-hour cap while exposing
  legal, asset, environment, authentication, hidden-test, and task-sampling
  limits. Metadata review can pass without granting download, API, GPU, or
  execution authority.

- The first MLRC executable-task slice now has an exact, no-download package
  gate. It binds 39 Google Drive/OpenML archives and their source identities,
  3.503 GiB of observed compressed bytes, per-task unpack ceilings, a 32-GiB
  free-space floor, and heterogeneous license evidence. Its separate policy
  resolves the narrow acquisition scope without pretending AWA has one license;
  all network, download, ingestion, API, GPU, and execution authority remains
  false. Generation as Content projects the decision as a compact review card
  instead of expanding the archive ledger on the homepage.

- API and GPU resources are now operationally explicit inside the shared
  resource directory. The Zhipu manifest uses the executable backend's
  `ZAI_API_KEY` binding, and the remote 8×RTX 3090 manifest records its SSH
  host, port, user, password environment binding, and RemoteForward topology
  without storing credentials or authorizing a login/workload. Project resource
  bindings can now advance after catalog changes while archiving their exact
  predecessor.

- Added a post-acquisition cohort inspector that revalidates approved requests,
  atomic receipts, exact local bytes, licenses, task sets, and scientific-use
  boundaries. The first real MLR-Bench ten-brief acquisition is correctly
  eligible for stagewise/package prepilots while remaining blocked for formal
  empirical and objective-progress claims. Registered qualification reports
  now appear on the Generation-as-Content project page with their exact
  readiness partition and blocker codes.

- Shared resources now use a hash-indexed v2 directory rather than only one
  inline catalog. Independent manifests explicitly cover DeepSeek V4.1 Flash,
  Zhipu GLM-5.3-Flash, blocked historical Bailian Qwen3.8-Max, the local 1×3090,
  the remote 8×3090 host, and the current Qwen3-VL-2B checkpoint. A project
  binding assigns all six to `scitaste-self-development`; catalog migration
  preserves prior observations and registry identity without deleting history.

- A project-superordinate compute registry now separates stable, secret-free
  API/GPU definitions in `configs/resources/` from changing local observations
  in `outputs/resources/`. Its CLI validates content-bound host evidence,
  initializes the global registry, registers typed official/owner observations,
  and reports current status without loading credentials, probing a host, or
  authorizing a workload. DeepSeek V4.1 Flash and GLM-5.3-Flash are catalogued;
  the owner's approximately 200-GB GPU-host storage report remains explicitly
  unverified pending a new automated observation.

- Evaluation planning now treats an execution cell as an internal accounting
  unit rather than a rigor target. Historical 100-unit matrices are ceilings;
  deterministic checks are not repeated, pilot variance selects formal task
  and seed counts, distinct tasks are preferred once within-task variance is
  small, and a second API provider receives only a powered model-robustness
  slice. A live 2026-09-12 official-source recheck confirms the DeepSeek v6
  callable ID, served revision, and conservative peak prices; authenticated
  calls must still record requested and returned identities separately.

- A dependency-free public project page now presents SciTaste's positioning,
  framework, implemented capabilities, local quick start, Generation-as-Content
  workspace, and honest ICLR 2027 research boundary. A least-privilege GitHub
  Pages workflow publishes only `site/`, skips safely until the repository's
  one-time Pages setting is enabled, and deploys automatically after later site
  changes.

- The paper, README, and public project page now share one publication-grade
  Figure 1. It separates Taste Case formation from the online control loop,
  distinguishes factual Knowledge from decision-precedent Taste, and makes the
  controller, bounded-worker, and deterministic-admission authority boundaries
  visually explicit in synchronized SVG, PDF, and draw.io sources.

- Generation-as-Content now generates a bounded heterogeneous evidence graph
  from each project's manifest, recent runs, papers, stage history, evaluation
  proposals, and registered results. Selecting a graph node exposes its exact
  evidence identity and can create one further immutable page in the same
  research conversation. Project-progress pages now use a decision brief plus
  a default-collapsed evidence vault instead of expanding every run and
  evaluation, and generated progress responses admit only the brief and graph.
  The permanent right inspector has been removed from the browser layout;
  proposal decisions and verified artifact previews appear inline only after an
  explicit action. The proposal controller remains non-executable and audited.
  The left drawer now manages only project-scoped conversation and immutable
  turn history. It is closed by default, previews from the desktop left edge,
  can be pinned by click or opened by keyboard/touch, and does not reflow the
  evidence surface. Project switching remains in the content toolbar; fixed
  views and advanced selectors live in one `Evidence tools` disclosure. The
  bottom composer is text-entry-first, bounded in height, supports
  Enter/Shift+Enter semantics, and keeps context selection secondary. The project home exposes
  four evidence-bound research-room launchers for direction,
  experiments/evaluation, paper/review, and risks/decisions, creating a
  conversation page only when selected. Unrenamed quick-intent histories now
  display the server-issued localized prompt label rather than an internal
  intent slug while retaining the slug as their stable stored identity.

- Dataset acquisition now has separate hash-confirmed approval and explicit
  download commands. Approval creates an immutable derivative without network
  access; download rechecks all evidence and authority, rejects redirects,
  media-type or byte-limit violations and existing destinations, stages the
  complete allowlisted transaction, and atomically publishes a self-hashed
  receipt with observed file hashes. Neither transition authorizes ingestion or
  experiment execution, and all tests use injected transport rather than a real
  download.

- The Generation-as-Content project home now promotes canonical, project-owned
  dataset-acquisition gate reports out of the run history into a compact
  decision card. It shows the exact request/report hashes, pinned item count,
  byte ceiling, allowlisted hosts, owner-approval state, and the non-authority
  boundary. A dedicated quick intent creates another immutable read-only review
  page; the interface still cannot download, ingest, or execute data. Invalid,
  oversized, escaped, or drifted registered reports fail closed.

- A selected, fully reverified formal evaluation result can now enter the
  ResearchState produced by a registered review-routing run. The new immutable
  transition records the project selection, proposal/result/assessment bytes,
  real external method identities, held-out task breadth, added evidence,
  completed experiment record, and exactly which obligations closed. It rejects
  pilot, robustness, incomplete, ineffective, unselected, or drifted results;
  one task cannot close multi-task validity, claim-specific concerns require
  claim-linked evidence, and text-only concerns remain open. A read-only command
  projects state-derived experiment proofs for the existing paper-revision and
  original-reviewer verification path without running a model or experiment.

- Admitted venue-review reports can now be materialized into a project-owned
  ResearchState routing run. The bundle rehashes the registered report, source
  state, routed state, actions, and one open obligation per concern, while
  recording zero new evidence and zero model calls. Broad evidence concerns
  with no reviewer-specified evidence type now receive category-specific,
  fail-closed defaults, preventing an unrelated new result from closing an
  effectiveness, external-baseline, or multi-task-validity concern.

- External method comparators now have a static, content-addressed translation
  contract before any upstream checkout or executable adapter is accepted. Two
  exact-commit audits show that MLR-Agent and Agent Laboratory cannot currently
  serve as unchanged-core, fully matched `DeepSeek-V4.1-Flash` comparators:
  task/model/sandbox/telemetry mappings are blocked and
  artifact/recovery work remains pending. The contracts preserve these as real
  unavailable conditions, reject unsafe shell templates and unpinned evidence,
  and never download or run upstream code.

- Acquired benchmark tasks now cross a dedicated content-addressed admission
  boundary before they may appear in an experiment proposal. The new
  `evaluation task-package` inspection binds one metadata-only selection, exact
  local file inventory, owner-approved acquisition receipt, input-license,
  held-out/source-disjoint, executable-signal, review-endpoint, and runtime
  policy evidence. It rejects path escapes, symlinks, extra files, hash drift,
  and cross-task substitution; inspection performs no network access and can
  authorize neither download nor execution.

- The current no-run idea-to-paper package-preference proposal is
  `formal-v6-package-prepilot`, pinned to official callable ID
  `deepseek-flash`, served version `DeepSeek-V4.1-Flash`, conservative peak
  prices, a new resource overlay, and governance v4. Its evidence ladder maps
  the draft-v6 review concerns to a clean-block prepilot, a separately powered
  formal study, paper evidence binding, and two independent human reviews;
  historical v4/v5 proposal bytes remain unchanged and non-authorizing.

- Internal whole-paper review reports can now be imported directly from one
  accepted project model-node invocation. The report derives provider/model
  identity from the verified response and binds the run, invocation, ledger
  entry, result, request, recording, raw response, prompt, and profile hashes;
  failed or cross-round entries cannot become review evidence. Legacy
  proposal-file reports remain readable without being upgraded retroactively.

- Whole-paper model review now sends an invocation-specific closed-world JSON
  Schema for registered claim/section identifiers, permitted evidence types,
  and allowed actions, and rejects concern categories whose proposed actions
  conflict with deterministic routing or whose experiment/evidence flags are
  incoherent. The current DeepSeek profile is
  `deepseek-flash` / `DeepSeek-V4.1-Flash` after the provider's 2026-09-12
  catalog update; requested and returned model identities remain separately
  recorded, while all earlier V4/V4.1 proposal and run bytes remain history.

- A metadata-only SciTasteBench v2 source screen separates AAAR, ARIES,
  OpenReview comments, and MLR-Bench by evidence role, license scope, source
  revision, and remaining admission gates. A companion decision brief fixes the
  first API/GPU models, populations, matrices, budgets, endpoints, and launch
  order without downloading data or authorizing execution.

- Project run status and bounded provider-failure metadata can now be updated
  through an optimistic-revision CLI operation with dry-run support, avoiding
  one-off manifest edits when a review or experiment call terminates.

- SciTasteBench v2 now has a natural-case curation and human-label boundary.
  Cases bind rehash-verified natural sources, source groups, and matched/placebo
  precedent provenance but contain no answer; at least two conflict-cleared
  human labels under one exact rubric version and tie-only adjudication are
  required before compilation. Formal suites fail below 120 cases, three
  domains, six decision families, a mismatched-Taste control, or content-bound
  rubric and precedent corpora. Benchmark runs also preserve
  declared versus reversed candidate order as distinct repeated-measure arms.

- Remote GPU readiness can now be supported by a typed, content-addressed,
  read-only host inventory instead of an unchecked `verified` label. The first
  8 × RTX 3090 inventory records device UUIDs and memory, driver/runtime tools,
  bounded root-storage headroom, and the absent Qwen3-VL-2B destination without
  retaining a host address or credential. A verified copied checkpoint requires
  a separate hash-bound attestation; inventory alone never authorizes transfer
  or execution.

- The evaluation resource ledger now supports evidence-only v2.3 overlays. The
  superseded v5 package proposal preserves its dated
  `deepseek-v4-flash` / `DeepSeek-V4-Flash-0731` provider snapshot as immutable
  no-run history rather than being silently edited. Content-addressed provider
  profiles cover venue review, full-paper drafting, and reviewer-driven revision
  without embedding a credential or authorizing a call.

- API and GPU evaluations now share a project-owned result-admission path.
  Cell records bind the exact proposal, plan, resource, telemetry, outcome, and
  artifact bytes; formal headline evidence additionally requires real matched
  cells, condition-blinded external review, and every preregistered SciTaste
  contrast against at least two independent methods. Primary conclusions are
  derived from their frozen interval rule. Complete small-model GPU robustness
  results remain explicitly ineligible for a headline effectiveness claim.
  Registered result bundles appear on the project home and feed separate
  lifecycle facts for scientific-evidence completeness, paper binding, and the
  final pre-submission evidence/review loop.
  Venue paper builds may now explicitly bind the currently selected complete
  result through `SCIENTIFIC_EVIDENCE_BINDING.json`. The self-hashed sidecar
  covers the exact result/assessment identities and every other paper artifact;
  paper opening, selection, review preparation, and lifecycle projection fail
  closed after result or manuscript drift. Existing papers remain unbound.

- Generated workspace identities now bind an explicit receiver-envelope
  contract and the exact materialized surface. Additive project-home schema
  changes therefore create a new immutable archive epoch instead of colliding
  with a valid older generation that used the same question and project
  revision.

- Experiment proposal diagnostics now have a deterministic seven-gate decision
  map for task scope, real comparator adapters, statistical design, temporal
  integrity, independent review, runtime resources, and exact-hash owner
  approval. It preserves every raw blocker in content-bound evidence while
  collapsing repeated per-cell/resource findings into a compact next-decision
  rail. The same projection is available through `project evaluation status`
  and on the Generation-as-Content project home; unknown future diagnostics
  fail closed into the integrity gate instead of disappearing.

- Project conversation catalogs now keep known older progress turns navigable
  as inert `archive_incompatible` entries after additive component-schema
  changes. Their stale renderer payload is never repaired or replayed, so a
  project home can survive upgrades without treating archived UI bytes as new
  authority.

- API and GPU experiment plans can now be materialized as immutable,
  project-owned no-run evaluation bundles. Each bundle binds the exact
  prelaunch manifest, resource corpus, gate report, five-critic review, and
  complete cell plan; `ProjectRuntime` rehashes the record and every nested
  artifact before selection or Generation-as-Content projection. The project
  home shows exact model/checkpoint identities, cell counts, unresolved gates,
  and the no-execution boundary without granting launch authority. New CLI
  commands register and select proposals with optimistic project revisions and
  transactional publication. The Zhipu proposal now binds the provider's
  documented `glm-5.3-flash` / `GLM-5.3-Flash` identity while leaving exact
  pricing and authenticated served-revision evidence blocked.

- Reviewer-driven full-paper revision is now a registered proposal-only model
  node. Its typed input binds the accepted source draft, target evidence scope,
  paper and review hashes, every concern, and optional self-hashed state-derived
  closure proofs. Text-only concerns may change prose; evidence and experiment
  concerns remain explicitly blocked without a valid proof, while proof-backed
  treatments must cite exactly the new registered evidence in revised
  paragraphs. The node cannot write files, run experiments, submit a response,
  close review, or impersonate the original reviewer. A separate content-
  addressed DeepSeek V4 Flash profile provides the long-form envelope without
  enabling live execution by itself. Accepted revisions can now pass through
  `project paper build-revision` into Stage 19 Markdown/TeX/PDF bundles with a
  self-hashed `PAPER_REVISION_TRACE.json`. The trace revalidates the source
  draft/revision ledger, exact review packet and reports, project-owned opening
  and closing states, new evidence, and completed experiment bytes. Author
  responses and original-reviewer verifications must bind the same proof;
  manuscript prose and arbitrary file hashes cannot impersonate new evidence.
  Concern IDs are unique across a complete review round.

- Project conversations now expose an explicit bounded-context control. A
  follow-up may select either no history or the latest eight immutable turns;
  the server revalidates their project, conversation, identity, and order before
  exposing prompt-only context to the optional intent classifier. Generated
  prose is never replayed as authority, and every result binds the selected turn
  IDs and context hash. Equivalent layouts now receive request-scoped generation
  identities, so distinct question pages cannot collide in the project archive.

- Project research topics can now be renamed without changing immutable turn
  pages or stable deep links, using a separate optimistic metadata revision and
  project-local cross-process file locks. The browser adds title-only topic
  filtering, explicit empty/conflict states, and bilingual controls; neither
  operation invokes a model or changes project evidence.

- Evidence-grounded full-paper drafting is now an additive bounded model node.
  It receives only registered claims, evidence, citations, limitations, venue
  sections, and an explicit numeric vocabulary; deterministic gates reject
  unsupported empirical prose, reference drift, missing headline claims or
  limitations, excess length, and invented numbers. Reader-facing Markdown
  omits internal trace identifiers while the typed proposal retains them in a
  sidecar. A content-addressed DeepSeek V4 Flash profile provides a 32,768-token
  long-form envelope behind the existing live-execution controls. Accepted
  ledger entries can now flow through `project paper build-draft` into a
  registered Markdown/TeX/PDF venue bundle with deterministic BibTeX citation
  rendering and a self-hashed `PAPER_DRAFT_TRACE.json` provenance record.

- The formal evaluation path now includes a real prompt-only `direct-agent`
  control adapter. One exact approved API cell can make one no-retry structured
  call, retain its complete request/response and proposal bundle, and enforce
  cell-local byte, token, latency, and cost ceilings inherited from the matched
  plan. Retrieval, Taste, tools, execution, repair, empirical evidence, and
  independent review are structurally absent and cannot be misreported as a
  completed idea-to-paper result.

- Generation as Content now opens without a manual credential field on loopback:
  the server establishes a Host-validated HttpOnly same-site session while
  preserving explicit bearer access for API clients. The default route is a
  global project index, every project has an evidence-grounded home, and user
  questions create project-owned research topics with immutable ordered turn
  pages. The active topic now expands those pages for direct navigation; a
  recognized older renderer page is isolated and labelled instead of breaking
  the whole project catalog. Generated documents and exact receiver surfaces
  persist across process restart; the bounded in-memory cache no longer controls
  history retention.
  Large projects also bound candidate admission before planning, and the
  deterministic progress view now favors structural summaries over exhaustive
  paper/artifact repetition. Generated turn headers now expose the user-facing
  `project / conversation / page` hierarchy and page ordinal, while internal
  workspace and turn identities remain in provenance details. Obsolete
  credential-field translations were removed so the browser shell consistently
  represents deployment-owned authentication rather than asking for model keys.

- Generation as Content now projects a registered AutoResearch evaluation
  synthesis as a compact lifecycle map, six-lens estimand palette, comparison-
  readiness ladder, and experiment-planning gate rail. The closed artifact and
  receiver distinguish executed, mixed, artifact, and simulated evidence;
  foreground key precedents while progressively disclosing context; and keep the
  main experiment on hold while exact tasks, matched adapters, power, expert
  calibration, and resources remain unresolved. The presentation policy is
  explicit Research Synthesis Taste and grants no execution authority.

- External evaluation resources now have a tracked, content-addressed v2 corpus
  covering MLR-Bench, EXP-Bench, MLR-Agent, AI Scientist-v2, and the pinned
  AutoResearchClaw `v0.5.0`. Exact repositories, dataset revisions, code-license
  hashes, custom obligations, requirements, and atomic evidence gates are
  machine validated. Readiness is derived separately for reference, code audit,
  benchmark tasks, and comparison systems; the experiment-design schema binds
  the corpus hash and rechecks every external framework/task before completeness.
  All five resources are currently reference/code-audit eligible, while no
  formal benchmark or external-system launch is admitted.

- Recursive AutoResearch evaluation design is now a typed, hash-bound contract
  rather than a prose-only plan. It separates held-out full-lifecycle,
  experiment-integrity, frontier-progress, decision, and self-development
  evidence; blocks self-referential headline tasks, pseudo external systems,
  unmatched budgets, incomplete statistics, and unvalidated judges; and keeps
  scientific design completeness separate from exact human launch approval.
  Bounded failure attribution distinguishes same-state model-limit candidates,
  framework limits/regressions, context/tooling gaps, resource failures, and
  unresolved causes. The accompanying accepted-paper audit replaces an
  arbitrary natural-task floor with an MLR-Bench/EXP-Bench-anchored proposal.

- Full Workflow can now request exactly one proposal-only native source repair
  after a deterministic static-admission rejection. The repair input binds the
  immutable failed generation and violation set; the replacement cannot change
  experiment identity, metrics, policy, paths, budgets, or execution authority,
  and must pass the identical admission policy before Bubblewrap execution.
  Accepted initial source causes zero repair calls, resume never repeats a
  completed repair, and a second rejection is terminal.

- Writing Taste now has content-bound, per-venue and per-archetype guidance
  distinct from mechanical submission compliance. The ICLR 2027 bundle
  co-locates its exact template contract, provenance record, five official
  reviewer-facing constructs, fifteen corpus-derived candidate principles, and
  six archetype overlays. Paper builds auto-discover the profile, bind it to the
  manuscript, persist `VENUE_TASTE_CONTEXT.json`, and expose its identity in the
  project paper manifest. The proposal-only semantic reviewer receives the same
  typed context; all profile rules remain advisory, corpus rules remain on
  `hold`, and neither submission eligibility nor scientific quality can be
  inferred from the profile.

- Phase 9 now has a read-only, integrity-aware matrix status command. It scans
  project-owned result roots, separates exact-protocol sources from historical
  protocol revisions, and admits a record only after the run manifest, cell
  checkpoint, request, execution record, and every declared evidence byte
  revalidate. Conflicting records fail closed, and the next execution/review
  batches preserve task/seed matching instead of treating any historical
  success as reusable.

- Writing Taste now includes a self-hashed whole-paper argument contract over
  the central question and answer, headline/supporting/boundary claims,
  archetype-aware evidence carriers, section delivery, high-attention entry
  points, and material limitations. Its deterministic audit separates
  unsupported claims, missing reciprocal evidence, and missing presentation
  carriers; rehashes bound manuscript and carrier artifacts; and remains
  explicitly advisory. Venue paper builds can own the contract and assessment
  beside Markdown, TeX, PDF, venue, manuscript, and surface-style checks. The
  SciTaste paper dogfoods the layer with an editable authority-loop figure and
  an evidence/inference-boundary result table without inventing the pending
  matched-budget result.

- Full Workflow now composes proposal-only native code generation, evidence
  advice, and Tool Intelligence through one typed project ledger. Historical
  receipts verify against their exact ledger prefix while later nodes remain
  type-checked through a shared extension registry. A deterministic evidence
  hotspot can execute one leased, registered, read-only tool; its observation is
  explicitly non-canonical and has no state-transition authority.
- Open-question intake can now choose a complete four-stage action bundle from a
  content-bound catalog. Domain, budget, authorized evidence types, and bounded
  keyword gates determine a reproducible selection before project mutation; the
  catalog and selected scenario bytes become run-owned inputs. This selects only
  registered actions and does not admit arbitrary model-authored execution.
- Generation as Content now carries an audited proposal through an explicit
  deterministic controller decision. Versioned fixed, workspace, and generated
  endpoints accept identity-only approval/rejection requests, revalidate the
  current snapshot and server-owned proposal, record the result exactly once,
  and grant at most a bounded read-only or approved handoff. Neither approval nor
  the browser mutates `ResearchState` or executes a tool.
- Tool Intelligence v3 now owns content-addressed Knowledge, Evidence, and
  registered-run bindings; durable leases, exclusive claims, start/result/
  observation records, hash-chained ledgers, exact replay, and fail-closed crash
  recovery; and a bounded semantic-hotspot bridge whose accepted payload remains
  advice rather than canonical evidence. A preregistered project-owned
  GLM-5.3-Flash study recorded 35/36 treatment resolutions versus 18/36 for the
  frozen router and zero scope violations, but the result remains a narrow
  preliminary internal signal with `scientific_effectiveness_claim=false` until
  independent blinded review and broader replication are complete.
- Generation as Content now includes fingerprinted, read-only structural and
  local-latency evaluation plus a dependency-free Chromium engineering probe.
  Responsive repairs keep the generated workspace focused and single-column at
  the tablet breakpoint. Every automated result explicitly excludes human
  usability and scientific-effectiveness interpretation; the powered,
  counterbalanced user study remains pending.
- Writing Taste now operates as a twelve-dimension, five-level scientific
  communication layer rather than a rhetorical-role lookup. Taste Cases and
  retrieval can bind writing level, section, transition, claim strength,
  citation density, style tags, and decision dimensions; an integrity-first
  deterministic assessor detects project-report structure and defensive
  framing, while a proposal-only semantic node may advise on paper strategy
  without editing files, inventing evidence, or omitting material limitations.
  Positive-scope principles are provenance-bound adaptations of the MIT-licensed
  `anti-defensive-writing-Skill`, subordinate to scientific integrity. The
  SciTaste manuscript dogfoods the new assessor and is reorganized around
  explicit evaluation questions instead of `Current Results`. Ordinary and
  venue-native manuscript bundles now carry a self-hashed Writing Taste
  assessment, and registered paper manifests bind that record independently of
  mechanical submission eligibility.
- Full Workflow can now admit a strict open-question `ResearchBrief` before any
  project mutation. A self-hashed launch plan binds the question, objective,
  exact budget, evidence requirements, success criteria, prohibited claims,
  workflow identity, and five registered inputs. Formal execution copies those
  inputs into the owning run and consumes the copies; dry-run remains
  mutation-free, resume verifies or completes the intake transaction, and
  content drift fails closed. The deterministic v1 planner admits registered
  scenarios and gives models proposal-only authority; it does not claim to
  synthesize those scenarios autonomously.
- Full Workflow finalization is now restart-safe after all four research stages.
  A write-once plan binds stage records, final state, manuscript source, figures,
  configuration, and paper identity; registered paper artifacts carry a closed
  per-file hash manifest. Resume reuses only a fully verified paper, archives an
  unregistered partial bundle or stale summary before rebuilding, and can repair
  a missing post-completion UI binding without repeating a model, retrieval,
  experiment, writing, or figure action. Registered-paper or binding drift fails
  closed.
- Legacy top-level outputs can now be migrated into the non-retrieval
  `scitaste-legacy-output-archive` project through a dry-run-first, content-bound
  utility. Atomic same-filesystem moves preserve payload bytes, pre/post tree
  fingerprints detect drift, project references are rewritten without flattening
  indirect stage aliases, and full archive verification remains independently
  repeatable. The local corpus now has 39 archived roots with 1,615 verified
  files; this reorganizes historical evidence without promoting it to a current
  acceptance claim.
- Content-bound venue submission packaging with a first ICLR 2027 contract,
  safe exact-template materialization, anonymous venue-native TeX, pdfLaTeX
  compilation, measured main-text page limits, citation/BibTeX closure, required
  statement ordering/page limits and leakage checks, long-form manuscript admission, self-hashed
  assessments, and revision-guarded project registration. The SciTaste paper
  compiles through the official style with an 8-page main-text boundary; this is
  a mechanical submission gate, not a scientific or peer-review verdict.
- Native execution profile `1.1` admits content-hashed external Python runtime,
  package, and model trees at derived read-only mount points. The sandbox selects
  only the registered interpreter/import/library paths, remains offline, permits
  an explicitly requested process-local ephemeral `/tmp`, fixes numerical-library
  thread counts, rehashes external resources after execution, and measures GPU
  allocation time separately from end-to-end verification time. A real RTX 3090
  Qwen3-VL-2B acceptance completed two text cases plus one image case with all
  three contract checks passing and about 4.27 GB peak allocated GPU memory. This
  is execution-boundary evidence, not a scientific-quality or superiority result.
- Content-bound native execution profiles for bounded dataset files or trees and
  explicit NVIDIA GPU authorization. Full Workflow copies datasets into the
  owning run, mounts them read-only at derived paths, binds every copied file to
  the action record, validates exact GPU identity/capacity and worst-case budget,
  and records actual device inventory plus measured GPU-hours. A dataset-backed
  end-to-end fixture and an isolated local RTX 3090 inventory test execute for
  real; that earlier device-only result is superseded by the separate content-bound
  Qwen3-VL-2B CUDA acceptance above.
- Tool Intelligence v2 adds expiring, single-use action leases and a deterministic
  one-step executor over registered content-addressed read-only handlers. Fresh
  project/state checks bracket handler execution, and returned observations stay
  advisory, non-executable, non-mutating, and outside canonical evidence.
- The Generation as Content receiver now provides complete English and Simplified
  Chinese presentation catalogs, refreshable route-local locale selection, safe
  English fallback, and in-place language changes that preserve evidence-bound
  workspace state without another model/API call.

- Manuscript outputs now carry an explicit `integration-fixture` or
  `research-working-draft` role and a self-hashed `ASSESSMENT.json`. The default
  Full Workflow paper is correctly treated as a publication-pipeline fixture;
  attempts to promote a short, structurally incomplete, or placeholder-bearing
  artifact to a research draft fail closed. The substantive SciTaste framework
  manuscript restores the specification title and has tracked Markdown and
  bibliography sources plus a project-owned 4,321-word, 10-page TeX/PDF package.

- Full Workflow can now request bounded native experiment source through a
  project-owned `native-code-proposal` model-node extension. A pre-call checkpoint
  binds the trusted experiment/metric/policy brief; the existing durable runtime
  retains exact request, raw response, provider identity, tokens, latency, cost,
  and no-repeat recovery evidence. Accepted output is atomically projected into a
  model-attributed proposal but remains non-executable until the independent AST
  admission gate and Bubblewrap runner accept it. Offline and double-gated
  GLM-5.3-Flash profiles use 8,192 output tokens, dry-run remains mutation-free,
  and rejected or unknown-cost live responses never reach a source file.
- Native CPU experiments now have a typed proposal and deterministic static
  admission boundary before Bubblewrap execution. Project-owned, self-hashed
  policy/proposal/admission/context records bind the exact proposed and admitted
  source, producer provenance, expected metrics, AST/import/literal statistics,
  runtime limits, and verdict. Unsafe or malformed proposals fail before stage
  execution while retaining rejection evidence; only byte-identical admitted
  source can reach the existing no-network sandbox, whose definition `1.1` also
  enforces the proposal's complete metric set at runtime. Full Workflow dry-run
  is mutation-free and exposes the verdict, and its default configurations now
  exercise this boundary.
- Provider-facing bootstrap and selected-action attempts now publish a durable
  `prepared → call_started → result_published` evidence chain. Each phase is
  write-once, self-hashed, predecessor-bound, and tied to the exact request,
  call specification, pre-call work tree, external-attempt number, result file,
  result identity, and terminal status. Resume can safely continue a prepared
  attempt, repairs a verified result whose final phase marker was interrupted,
  never repeats an ambiguous started call, and increments the external attempt
  only after an independently verified failure.
- Project-owned AutoResearchClaw actions now recover a successfully recorded
  external result through deterministic decision/state/verification publication
  without a second provider call. A pre-call invocation binds the exact state,
  action, manifest, and decision intent; recovery revalidates the pinned command,
  predecessor checkpoint, complete working tree, incremental cost, decision,
  state, and summary. Bootstrap and selected-action runs use an exclusive run
  lock, permit hard-crash recovery only for a verified success, verify failed
  results before retry, and block every ambiguous unrecorded outcome.
- Project-owned Discovery can now opt into an immutable native Knowledge
  context. The run copies a strict provenance-bearing corpus, records and
  independently reproduces its deterministic retrieval plan, exposes those
  findings to bounded hypothesis semantics, and requires the native `SEARCH`
  result, scores, input hash, execution record, decision, state reference, and
  project metadata to agree. Binding drift and artifact tampering fail closed;
  completed-step recovery performs no second retrieval.
- Evidence-supported Discovery can now opt into a typed `discovery-ideation`
  node. It proposes one problem and three to eight divergent idea seeds from the
  active hypothesis and registered observations, but cannot rank/select an
  idea, assign actual resources, call tools, mutate state, or execute work.
  Unknown evidence, mismatched hypothesis identity, duplicate mechanisms,
  unsupported or over-budget cost estimates, and unbounded values reject before
  state publication; accepted content joins the same cumulative semantic ledger
  and exact-resume path as hypothesis and reformulation proposals.
- Contradiction-triggered Discovery reformulation can now opt into a second
  typed semantic node. It receives only the predecessor hypothesis and bounded
  registered observations, must cite an actual parent contradiction, cannot
  select the reformulation action, and appends a costed reference to the
  project-verified semantic history. Cumulative scenario budget admission and
  no-second-call recovery apply across both semantic nodes.
- Project-owned Discovery can now replace fixed `hypothesize` prose with an
  opt-in, typed `discovery-hypothesis` model proposal. The node sees only the
  registered landscape, cites only registered sources, chooses only bounded
  probe types, receives no action/tool authority, records usage before use, and
  binds its request, proposal, recording, and ledger hashes into the immutable
  Discovery step and state. Rejection publishes no state, while resume reuses a
  completed invocation without another backend call.
- The durable model-node runtime now accepts validated domain extension
  registries without allowing extensions to replace built-in nodes. A complete
  chained ledger can expose one verified entry through the same typed registry.
- Real, composable `hypothesize`, `probe`, `reformulate`, `ideate`, and
  `portfolio select` commands replace the Phase 4 CLI placeholders. Each command
  validates scenario/state identity, preserves controller selection and executor
  success gates, and publishes a new content-addressed state lineage with a
  hash-bound command decision log instead of mutating its input.
- Project-owned advancement for those discovery operations, including
  optimistic command reservation, immutable step directories, a self-hashed
  run head, portable step receipts, independent state/decision/transition
  verification, mutation-free preview, and zero-repeat finalization recovery
  after an interrupted metadata commit.
- A content-addressed executable diagnosis benchmark with an exact canonical
  entrypoint, 1,944 generated packets, three registered seeds, independently
  derived factor effects, and a cross-seed failure-boundary criterion.
- Source-verified factorial diagnostics now remain authoritative through every
  analysis debate role, synthesis, outline, draft, and audit. Publication
  projections retain the complete seed matrix and boundary counts while
  excluding machine-record and internal task identifiers.
- Proposal-only Tool Intelligence contracts and durable runtime support for
  bounded plans over Knowledge query, Evidence inspection, and registered-run
  comparison, plus schema-pinned structured-repair proposals. Provider-native
  tool calls remain untrusted and neither node can execute a tool or mutate
  canonical state.
- A loopback-only, bearer-protected OpenAI-compatible bridge for one explicitly
  pinned local Transformers checkpoint, plus an executable Qwen3-VL-4B study
  launcher that preserves the existing first-party Stage 8--18 adapter.
- A project-owned RTX 3090 diagnosis/base execution that completed hypothesis
  generation and experiment design before the registered 20,000-token pilot
  ceiling blocked code generation, retaining exact real local token and timing
  evidence without fabricating a complete cell.
- Failed study launchers with a schema-valid result now retain their exact
  counters and evidence class even when the child exits non-zero; a non-zero
  child can never promote itself to success.
- Local preacceptance failures that reached real experiment execution, analysis,
  figures, research decision, and outline are retained as immutable evidence;
  missing diagnostic counts, negated factorial observations, and contaminating
  statistical shorthand now fail before additional paper tokens are spent.
- The next clean local attempt is also retained as a zero-token hardware failure:
  the RTX 3090 reported NVIDIA Xid 79 (GPU fallen off the bus) before an admitted
  model request. It is resumable evidence of an operational blocker, not a
  framework failure, completed cell, or effectiveness result.
- A progress-first Generation as Content workspace with evidence-derived quick
  intents, bounded free questions, closed server-owned component planning,
  deterministic fallback, dynamic native layouts, exact process-local surface
  retention, and fail-closed finite model-response budgets.
- A first-party Bubblewrap experiment runner for registered Python source, with
  a shell-free launcher and no network/host-project/GPU/writable-filesystem
  access, process and resource ceilings, bounded exact stdout/stderr, and
  fail-closed availability.
- Strict replicate measurement records with independent metric aggregation,
  dispersion/stability derivation, source/artifact hashing, and Evidence Workflow
  consumption in place of the configured result fixture.
- Project-owned native execution records with contiguous predecessor hashes,
  state/action/input/artifact binding, exclusive publication, resume-time
  decision reconciliation, and tamper rejection.
- Real local Knowledge Library retrieval in the default Full Workflow, including
  a content-bound run-local context, ranked-result artifact, measured wall time,
  and machine-portable library locators.
- A dependency-free `SciTasteNativeExecutor` is now the committed Full Workflow
  default, with typed capability receipts, explicit mock compatibility mode,
  shared execution across all four stages, and fail-closed state advancement.
- ADR-028 defines SciTaste as the independent product, retains unmodified
  AutoResearchClaw only as an optional baseline/compatibility adapter, and
  separates common-executor ablations from future independent-system evidence.
- A root MIT license for SciTaste's own package and repository artifacts.

- Double-gated live GLM-5.3-Flash advice in `run full`, with a content-addressed
  profile/config, pre-provider evidence checkpoint, exact already-paid response
  recovery, single-count usage accounting, stale-revision rejection, and
  fail-closed no-repeat handling when provider completion is ambiguous.
- A real GLM-5.3-Flash Full Workflow engineering run that completed all four
  stages and a PDF while correctly rejecting its advisory for missing price
  telemetry and an out-of-policy action.
- An opt-in offline evidence-stage model advisory for `run full`, with immutable
  real-state projection, content-bound config/profile identity, proposal-only
  output, exact runtime ledger/recording evidence, stage-checkpoint binding, and
  verified no-call resume.

- A durable project-scoped model-node runtime with layered generation/admission/
  cumulative budgets, project-revision call gates, restart-safe hash-chained
  outcomes, exact replay, hardened no-symlink evidence storage, and a narrow
  proposal-only facade and CLI.
- An evidence-native seven-view project workspace with trusted run/stage/paper/
  blocker/comparison/proposal navigation, visible-artifact-only inspection,
  project-bound audit replay, directory-descriptor-safe audit publication, and
  stale browser-catalog clearing on project changes.
- A project-owned AutoResearchClaw Stage 1–2 bootstrap with pre-call identity,
  exact prerequisite validation, immutable reusable source receipts, telemetry
  accounting, resumable attempt archives, paid-result recovery, and a verified
  receipt-bound handoff to the selected Stage 3 action.
- A live GLM-5.3-Flash acceptance of that owned Stage 1–3 handoff, including
  independent status rehash, exact receipt/manifest bindings, and explicit
  token-ceiling, missing-cost, web-search, and effectiveness limitations.
- A project-owned AutoResearchClaw action lifecycle with immutable imported
  inputs, self-hashed run/verification manifests, exact status verification,
  failed-attempt archives, resume identity checks, CLI planning/execution, and
  inert Zhipu GLM-5.3-Flash templates.
- A live project-owned GLM-5.3-Flash Stage 3 preacceptance under the SciTaste
  self-development project, with exact hashes, token telemetry, and explicit
  cost/search-quality limitations.
- An explicit non-promotable unpriced engineering mode for real bounded model
  nodes, plus a project-owned GLM-5.3-Flash seven-case probe with exact live HTTP
  evidence, checkpoint binding, and honest cost/review blockers.
- Pre-semantic live-response retention for model-node pilots, including exact
  request/body hashes, credential-free project evidence, failed-attempt archive,
  resume validation, and final verification binding.
- Project-owned bounded-model-node pilot orchestration with strict
  content-addressed configuration, explicit live authorization, immutable
  case-chain checkpoints, failed-attempt archives, resume-aware dry-run, exact
  recording verification, machine-readable CLI status, and ProjectRuntime
  lifecycle binding.
- A loopback-first authenticated generative-UI application with a packaged fixed
  receiver, closed project/surface/event API, stale-event revalidation,
  project-owned replayable audits, and proposal-only receipts.
- Integrity-checked matched-study resume with self-hashed run/cell checkpoints,
  exact artifact revalidation, preserved failed attempts, output-root locking,
  and a ProjectRuntime-owned partial/complete execution boundary exposed by
  `study project-run`.
- Controlled `run full --resume` support with self-hashed stage checkpoints,
  contiguous-prefix reuse, preserved failed attempts, and fail-closed artifact
  integrity validation.
- A trusted ProjectRuntime-to-surface factory and `project surface build` CLI
  that transactionally publishes validated renderer and audit bundles without
  granting generated actions execution authority.
- Project output catalogs now list versioned trusted surface bundles beside each
  owning project and expose their content fingerprint and component files.
- A fail-closed OpenAI-compatible structured backend for bounded model nodes,
  including pinned provider/model identity, exact raw-response hashes, mandatory
  token/cost provenance, bounded retries, and an inert GLM-5.3-Flash example.
- A versioned SciTaste self-development model-node pilot runner with isolated
  deterministic/scripted/replay/live conditions, canonical reports, explicit
  external measurements, and blockers for every missing acceptance input.
- Phase 0/1 controller skeleton and nonlinear demo.
- AutoResearchClaw v0.5.0 as a pinned execution substrate.
- CI, contribution workflow, roadmap, architecture record, and issue templates.
- Phase 2 fixed-candidate intrinsic calibration, metrics, and versioned fixture.
- Provider-neutral preference backend contract with scripted, exact replay,
  recording, and opt-in OpenAI-compatible implementations.
- Example direct-provider configurations and an API provider strategy.
- Phase 3 Knowledge/Taste schemas, separate JSONL stores, provenance-preserving
  taste cases, stage-aware retrieval, and retrieval-augmented decisions.
- Phase 4 unified Hypothesis-Probe-Reformulate loop, structured landscape,
  diagnostic probes, problem/idea formation, portfolios, and evidence-backed
  ideation.
- Offline weak-intuition and strong-hypothesis discovery scenarios and acceptance
  tests.
- Aggregate manifest for the first Bailian/Qwen intrinsic calibration smoke run.
- Phase 3 local-only, license-gated corpus ingestion with provenance hashing,
  deduplication, rejection reporting, and separate Knowledge/Taste persistence.
- Phase 3 rights-scope auditing, per-record article licence enforcement,
  quarantine-first external Taste Cases, deterministic ARIES/CASIMIR projections,
  and a real-source aggregate acceptance manifest.
- Phase 5 claim/evidence graphs, gap analysis, experiment planning,
  interpretation criticism, routing, and state-integrated evidence workflow.
- Phase 6 evidence-gated Narrative Spine, hierarchical writing contracts,
  rhetorical-role retrieval, decomposed writing critics, structured reviewer
  concerns, research obligations, evidence-aware closure, and paper revision.
- Offline support, uncertainty, overclaim, contradiction, Phase 4 resume, and
  evidence-backed pivot acceptance scenarios.
- Phase 7 Figure Contract, figure-need assessment, visual-role retrieval,
  semantic reconstruction, editable SVG/draw.io export, ten-dimension visual
  criticism, and object-level patch history.
- A five-case visual-taste calibration suite and aggregate Bailian
  `qwen3.8-max` smoke-run manifest.
- Phase 7.5 AutoResearchClaw prerequisite/output validation, hashed artifact
  import, stable adapter sessions, wall-time accounting, bounded compatibility
  bootstrap, and one-action substrate workflow/CLI.
- A real qwen3.8-max AutoResearchClaw Stage 1–3 aggregate acceptance manifest and
  a regression-tested SciTaste self-iteration dogfooding case.
- Phase 8 SciTasteBench schemas, an independent six-family fixed-pair suite, five
  condition-isolated evaluation modes, robustness/transfer/calibration metrics,
  paired Base comparisons, exact backend replay support, and hashed reports.
- Phase 9 matched-budget protocol schemas, four-category task assets,
  deterministic/blinded run-matrix planning, six-dimensional budget and
  telemetry audits, expert-panel eligibility gates, and system-metric comparison.
- An opt-in, lazy, local-only Transformers preference backend with pinned model
  identity, greedy decoding, exact recording support, and a Qwen3-VL-4B example.
- An aggregate RTX 3090 Qwen3-VL-4B Base/Full SciTasteBench smoke record.
- Phase 9-B shell-free, isolated and resumable study-cell execution with bounded
  process groups, standard adapter results, runner-owned timing, artifact
  containment/hashing, and atomic per-cell checkpoints.
- Formal/pilot protocol scope enforcement and a 16-cell local Qwen3-VL-4B pilot
  plan that cannot become headline evidence.
- Content-addressed fixed-generator task contracts, a frozen no-live-search
  snapshot, and the pinned Bailian `qwen3.8-max-2026-09-02` formal protocol.
- Real four-condition adapters over unmodified AutoResearchClaw Stage 8–18,
  including isolated Knowledge/Taste augmentation, Full controller traces,
  wire-token/cost telemetry, frozen-network controls, and artifact audits.
- Formal-adapter contract gates for generated experiments, exact cumulative
  token ceilings, resumable/finalizable upstream runs, metric normalization, and
  bounded refinement-log retention.
- Idempotent formal-cell finalization and cumulative runner-owned wall/GPU
  accounting across failed or interrupted cell retries.
- A content-hashed selected-experiment evidence projection with registered metrics,
  bounded per-seed stdout evidence, source hashes, and publication consistency
  audit metadata.
- A pre-paper Stage 14 evidence gate and hash-logged exact identifier sanitizer,
  preventing a contradictory analysis from spending paper-generation tokens.
- A pre-review Stage 17 draft gate, preventing an evidence-inconsistent manuscript
  from spending peer-review tokens.
- A pre-draft Stage 16 outline gate and three-seed publication checks, rejecting
  a pipeline-run count misreported as statistical `N=1` while preserving genuine
  zero dispersion when the registered seed matrix supports it.
- Process-local source-verified sandbox traces for runtime-repaired experiments,
  preserving raw-output hashes and registered seed evidence that upstream omits;
  normalized metrics are rechecked against those traced raw values.
- Synthetic-execution semantics in the selected-evidence contract, with
  assertion-aware checks that prevent CPU simulations from being presented as
  language-model inference while retaining valid negations and limitations.
- Structured frozen-source bibliography projection for formal tasks, allowing
  writing stages to cite only registered sources without live search; offline
  cells also suppress upstream Crossref/arXiv citation verification.
- Publication-completeness gates for duplicate/missing sections, placeholders,
  invented citations, unresolved figures, complete per-seed matrices, and
  descriptive dispersion.
- A deterministic offline manuscript packager that emits Markdown, standalone
  TeX, bibliography, copied figure assets, a build record, and PDF when XeLaTeX
  is available, without an additional model call.
- A canonical `SCITASTE_EVIDENCE_JSON` stdout record for generated formal
  experiments, with exact condition/seed keys and internally verified mean and
  population-standard-deviation values.
- A pilot-scoped Zhipu GLM-5.2 matched-study protocol and launcher for
  cross-provider preacceptance without contaminating the registered Qwen study.
- A generated, project-centric output catalog, canonical
  `outputs/projects/<project-id>/` ownership boundary, global paper aliases,
  per-project current-run Stage browser, bilingual 23-stage reference, and
  stable naming rules for future runs.
- A same-provider Zhipu GLM-5.2 four-condition engineering preacceptance with
  real Stage 8–18 experiments and independently packaged Markdown/TeX/PDF
  manuscripts for Base, Knowledge RAG, Taste Library, and Full SciTaste.
- A project-level SciTaste self-development record linking the Phase 7.5 and
  Phase 9 dogfooding evidence, plus a proposed bounded model-node
  tool-intelligence decision with explicit alternatives, costs, safety gates,
  and acceptance criteria.
- Diagnostic Base/Full capability-boundary reports and same-suite, same-seed
  cross-model comparison with content-hashed CLI output.
- A provider-SDK-free Zhipu `glm-5.3-flash` example through the existing
  OpenAI-compatible backend.
- A typed ProjectRuntime with atomic scaffolding and manifests, optimistic
  revision locks, registered run/paper ownership, safe navigation aliases,
  content-hashed snapshots, backward-compatible legacy loading, and project CLI.
- Opt-in bounded semantic model nodes for review parsing, interpretation-threat
  analysis, and ambiguity-triggered action ranking, with strict typed outputs,
  cumulative cost gates, request-mutation detection, recording, and exact replay.
- A non-executable generative UI contract with 11 closed native-component
  schemas, revisioned evidence bindings, proposal-only interactions, a fixed-shell
  renderer projection, deterministic fixtures, and a trusted ProjectRuntime
  adapter that hashes project-owned runs, stages, papers, and artifacts. Accepted
  surface revisions and proposal receipts can be persisted in an atomic,
  hash-chained JSONL audit log and semantically replayed.
- A working `scitaste run full` offline composition that carries one
  `ResearchState` through Discovery, Evidence, Communication, reviewer-driven
  evidence resolution, and editable Figure generation inside one registered
  project run; it emits readable stage records and a registered
  Markdown/TeX/PDF paper bundle with an evidence-bound UI snapshot.

### Changed

- Communication and Figure workflows can now resume a compatible prior state,
  preserving hypotheses, experiments, claims, decisions, writing, and figures
  across the full project lifecycle. Registered run metadata can be finalized or
  failed under the same optimistic project revision guard.

- OpenAI-compatible backends now make bounded semantic-format repair attempts and
  record attempt count, latency, and raw-response hash.
- Resource feasibility now uses cumulative usage; `ADVANCE` is stage-contextual
  and `DROP` creates a terminal project state.
- The Bailian example backend now pins `qwen3.8-max` for the current opt-in smoke
  contract.
- The formal matched-budget endpoint is peer review (Stage 18); independent
  blinded reviewers, rather than condition-dependent revision retries, own the
  final concern-closure judgment.
- A clean, frozen-protocol Qwen3.8-Max base cell now passes the complete formal
  launcher with content-addressed paper, audit, trace, and upstream manifest.
- Fixed the formal generator instruction to use `numpy.random.default_rng` and
  added complete-condition parsing for `condition: mean=...` metric summaries.

### Fixed

- Fresh development installs now include the NumPy dependency required by the
  frozen diagnosis benchmark kernels, so the complete CI matrix no longer relies
  on packages left over in a maintainer environment. Ubuntu 24.04 CI runners now
  load the distribution's restricted Bubblewrap AppArmor profile and prove the
  native no-network sandbox before testing, without disabling the system-wide
  user-namespace policy. The public README is also a shorter project entry point,
  omits the CI-status badge, and links to the public project page and paper Figure
  1; detailed implementation and research boundaries remain in the linked docs.

- The public `scitaste.writing` package now lazily exposes review-dependent
  paper-revision context APIs, removing a cold-import cycle that could prevent
  `scitaste.generative_ui` from loading when its tests or API were imported
  before the review package.

- SciTasteBench semantic hashes now canonicalize unordered transfer axes, so
  identical suites retain the historical v1 hash across Python processes and
  hash seeds instead of intermittently producing a second identity.
- Output catalog discovery now reads the canonical `surface_fingerprint` binding
  from a generated surface's renderer while retaining legacy in-surface
  `fingerprint` compatibility, so current project interfaces no longer appear as
  `unknown`.
- Generic `model-node runtime status|verify` now loads the shipped additive
  Discovery node registry, so a valid hypothesis/reformulation/ideation ledger
  is independently readable outside `project discovery verify`.
- Semantic runtime files now bind their complete non-secret backend fixture
  configuration and construct scripted backends for the actual command-derived
  invocation ID. This prevents a later semantic command from accidentally using
  the initial-hypothesis request key and makes fixture drift change resume
  identity.
- Discovery lineage verification now requires the first semantic reference to
  persist across every successor state instead of incorrectly expecting later
  commands to erase it. Metadata-only recovery is recorded on the run with a
  cumulative count and last recovered command identity.
- AutoResearchClaw staged actions now require fresh exact-stage completion
  evidence, reject unsafe artifacts and invalid cost logs, preserve partial
  timeout telemetry, apply configurable cumulative-token limits, and charge only
  the incremental API cost over an imported source run.
- Full-workflow completion can no longer point at a summary before that summary
  has been durably written.
- Model-node pilot runs now become the selected project run, validate reusable
  evidence before a resume mutates project metadata, account for resume attempts,
  and reject disagreement between verified evidence and registered run hashes or
  final status. Resume can finish a registration interrupted after both final
  evidence files were verified, without rerunning cases; half-published final
  evidence remains rejected.
- Pytest now imports test modules by package path, allowing independently
  developed feature suites to use the same test filename without collection
  collisions after branch integration.
- The Makefile now exposes the same pytest-cov coverage command used by CI.

- Study-cell resume now rewinds to the earliest missing publication stage;
  corrective `incorrectly asserted N=1` prose no longer trips the single-seed
  gate; formal prompts inject the contract-derived packet total and prohibit
  per-example model refitting.
- Condition-first `mean_balanced_accuracy` seed rows and explicitly superseded
  cached/fabricated-metric prose now pass evidence auditing; repeated manuscript
  image references no longer duplicate artifact-path entries.

- CI now initializes the pinned AutoResearchClaw submodule before running the
  substrate verification test.
- Outlines that merely promise a later evidence table now receive a deterministic
  checkpoint from the source-verified seed matrix before the draft gate; missing
  local draft images and their adjacent captions are removed rather than
  fabricated, while unsafe and remote image targets remain rejected.
- Interrupted study runners terminate their isolated child process group so an
  orphan cannot contaminate a later attempt for the same cell.
- Formal metric normalization now prefers complete successful execution evidence
  when an upstream repaired-run record omits stdout, and excludes dispersion
  values from primary-metric aggregation.
- Formal metric normalization now accepts a complete registered condition-score
  vector and derives the preregistered aggregate only when every condition is
  present and numeric.
- Formal metric normalization now accepts complete
  `condition: overall_<primary_metric>=...` summaries while still rejecting
  partial registered-condition vectors.
- Formal metric normalization and seed-evidence parsing now accept
  `Condition '<name>': primary metric ...` summaries and condition-scoped
  `Seed <n>: ...` rows. Adapter-derived aggregates remain admissible only when
  every source value is present in the source-verified raw trace.
- Formal seed-evidence parsing now accepts seed-scoped `Condition` blocks whose
  metric is emitted on the following `primary_metric: mean=...` line. It derives
  population cross-seed dispersion from the complete registered seed vector
  instead of mistaking an across-cell spread for cross-seed uncertainty.
- Legacy formal outputs using `condition=<name> mean_ba=<value>` rows are parsed
  under their enclosing seed blocks. Evidence fields lacking a complete seed
  vector are excluded, preventing similarly named factor-effect rows from being
  promoted to registered methods.
- When both an initial and runtime-repaired sandbox succeed, formal selection
  now pairs the retained mutable version directory with the sandbox trace whose
  executed-source hashes match it. Metrics and stdout are never borrowed from a
  successful but superseded source version.
- The three-seed analysis audit now recognizes `erroneously claimed N=1` as an
  explicit correction while continuing to reject unqualified single-seed
  assertions.
- Canonical machine evidence now overrides heuristic stdout metrics after its
  complete condition-by-seed matrix is verified. The cross-method primary
  aggregate is recomputed from registered condition means, and its derived
  provenance is recorded separately from directly observed condition metrics.
- Frozen-contract validation now accepts an AST-literal `CONTRACT_SPEC` only
  when its nested factor, seed, sample, method, metric, and generator values
  exactly normalize to the registered contract. The canonical declaration
  remains preferred, and any changed registered field is still rejected.
- Independent stdout seed-coverage validation now recognizes `seed=<id>` and
  `seed: <id>` condition rows while excluding aggregate phrases such as
  `examples per seed: 648` and `Total/seed: 648`. Identification is restricted
  to explicit seed rows instead of scanning arbitrary prose; machine evidence
  still supplies the authoritative condition-by-seed values.
- Seed-row discovery now accepts `Condition=<name> Seed=<id>
  BalancedAccuracy=<value>` records and rejects decimal factor-effect rows such
  as `seed: 0.008292` rather than truncating the decimal into an identifier.
- The immutable contract literal and canonical machine-evidence requirement now
  live in the Stage 10 system prompt as well as its initial user prompt. Upstream
  code-review fixes and topic-alignment regeneration therefore receive the same
  constraints instead of silently dropping them.
- Three-seed publication audits now classify `do not infer N=1` and `do not
  derive N=1` as prohibitions rather than affirmative single-seed claims.
- Single-seed audits now also recognize prohibited, forbidden, rejected, or
  avoided N=1 summaries as corrective language rather than evidence collapse.
- Synthetic-scope audits now recognize `do not` and `must not` limitations on
  internal model signals while retaining rejection of affirmative neural-model
  measurement claims.
- Formal analysis and paper prompts now treat the successful Stage 13 refinement
  as authoritative over superseded failures, while task manuscripts reject
  internal generator/provenance identifiers and missing selected primary metrics.
- Corrected finalization stage detection for quality gate, knowledge archive,
  publication export, and Stage 23 citation verification.

## Unreleased · Public research workspace

Added optional project dossiers, branch publication routes, safe Route/history result projections and owned execution adapters. Fresh installs remain empty and offline; private records, upstream author code, datasets and account files are excluded.
