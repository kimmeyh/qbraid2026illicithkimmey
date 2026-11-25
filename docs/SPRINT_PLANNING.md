# Sprint Planning

Adapted 2026-11-24 from hsbc-qfraud-phase2, which adapted it 2026-08-30 from spamfilter-multi's SPRINT_PLANNING.md. Sprint, F#, IMP, block (B1-B5) and amendment numbers in rationale notes refer to the hsbc-qfraud-phase2 history; the file and module names in those notes are that repository's. Governs how sprints are scoped, staffed, estimated, and carded. Execution mechanics live in SPRINT_EXECUTION_WORKFLOW.md.

## Team roles

| Role | Assigned to |
|---|---|
| Customer Representative / Product Owner / Agile Coach / Scrum Master / Chief Architect / Chief Developer / Chief Test Engineer | Harold Kimmey (the team lead) |
| Assistant Scrum Master, Architecture Development Team, Senior Test Engineers, Development Team | Claude Code (whichever model executes the task; parallel subagents allowed) |
| Lead Developer | Claude Code top tier (Fable 5 preferred, Opus otherwise) |
| Senior Developers | Claude Code Sonnet (subagents) |
| Developers | Claude Code Haiku (subagents) |

## Activities requiring the top tier (Fable/Opus) -- MANDATORY

Sprint planning; retrospectives; backlog refinement; architecture/protocol deep dives; ADR authoring; best-practices research; security-sensitive review; adversarial review passes on the write-up or submission; any statistical-methodology decision touching a frozen protocol. Implementation tasks (loaders, scripted runs, doc edits) may be delegated to Sonnet/Haiku subagents. Before starting a top-tier activity, confirm the active model is top tier; escalate if not.

## ADR-first approach

Architectural or protocol-shaping changes get an ADR designed and team-lead-approved BEFORE implementation. If this project freezes a preregistration, it becomes the master ADR for methodology; ADRs in docs/adr/ record engineering decisions around it (pipeline structure, data handling, tooling). Amendments to the frozen protocol are ADR-class decisions with their own dated log.

## Audience-first rule for deliverables (Sprint 4 retro improvement 3)

Before drafting ANY external-facing document (results memo, paper section, sponsor package, submission artifact), state at the top of the task: who reads this, and what must they believe or decide after reading it. That statement shapes structure and emphasis, and it belongs at the START of the task -- a framing correction after the draft exists costs a rewrite. (Sprint 4: the production-bound framing arrived after the results memo was drafted and materially changed it.)

## Config-provenance check (mandatory when porting configs; Sprint 3 retro improvement 2)

A frozen or tuned configuration carried from one dataset to another is a HYPOTHESIS, not a setting. Planning any item that ports a config records where the config came from (dataset, class balance, scale) and sanity-checks it against the target's characteristics -- imbalance first. A config whose provenance data differs materially gets a cheap proxy/smoke evaluation before full runs.

## Capability pre-flight (mandatory for tool-dependent items)

Any item that depends on an external capability (a quantum SDK or provider feature, a simulator behavior, a dataset endpoint, a library API) gets a ~5-minute spike proving the single primitive it depends on BEFORE the item is estimated or built. If the spike fails, the item is re-scoped first. Also applies to environment preconditions in validation steps: confirm the environment actually works now, do not assume.

**The pre-flight inventories CODE, not only documents (Sprint 10 improvement 6).** Grep the source tree for whatever the item is about to change, not just the docs that mention it. F40's card listed four documents referencing the path being moved and was verified against exactly those four. It missed `data.py`, which hardcoded the ULB dataset location -- so the repository that Appendix C promises "regenerates every figure" would have worked on no machine but the author's. The card was right about every document and silent about the one line that mattered.

**AND IT INVENTORIES THE DOCUMENTS THAT ALREADY HOLD FINDINGS (IMP-2, Sprint
20 retrospective).** The converse of the rule above, and it cost most of a
task. For any item about a hardware block, a dataset or an external result,
read these BEFORE estimating:

- `docs/TROUBLESHOOTING.md` -- the symptom index; search it first, it is one
  lookup
- the hardware request document for the block, if one exists
- any result or reconciliation document for that subject (`docs/*_RESULT.md`,
  `docs/*_RECONCILIATION.md`)
- the results memo, if one exists
- **the frozen protocol, once there is one**, the sections that define the
  block, arm or cell (IMP-1, Sprint 21)
- **for any NEW RUNNER: the proven runner for the same kind of call and its
  submission helper**, once one exists. Copy its path; do not write a new one
  (IMP-1, Sprint 21)

These are the places findings actually land. The broad version ("grep docs/")
was too vague to be followed reliably.

**AND IT CHECKS THE CARD'S OWN CLAIMS AGAINST WHAT EXISTS (IMP-1, Sprint 22
retrospective).** Before a card is scheduled:

- every acceptance test and falsifier names its input files, and each one
  is confirmed on disk (`ls` or `git ls-files`), not assumed
- every library option, parameter or endpoint the card names is confirmed
  in the INSTALLED package (`inspect.signature`, or a grep of
  `.venv/Lib/site-packages/<package>`), not in a document about it
- a diagnosis in the card ("X fails because Y") is reproduced once, and the
  fix is checked against the reproduction, before it is estimated

(Sprint 22, three cards. F17's acceptance test named the B2 pools, which were
never stored, and B2's samples, which were stored truncated; the test could
not run as written. F124 named `batched_qboost_enabled`, which eqc_models
0.21.0 does not have; it came from an off-repository document about another
version. F125 diagnosed a stale ref; correcting the ref alone still blocked.)

**And before declaring anything "blocked on the team lead" or "not defined in
this repository", search the repository for it** -- the card's own earlier
bullets, the preregistration, the commits that touched the subject. Absence
is a claim, and it needs the same evidence as presence (IMP-1, Sprint 21).

(Sprint 21, three times in one sprint. Task A was declared blocked on the team
lead for a configuration the F90 card had recorded on 2026-10-03, two bullets
above the dependency line. B5 was reported as having "no definition in this
repository" when PREREGISTRATION section 10 lists it. And the B4 and B5
runners hand-built the request sent to QCi with invented field names, while
three proven runners submitted through `eqc_models` and
`run_hardware_b3._submit_via_eqc`'s docstring said why not to; QCi rejected the
one that reached it. CLAUDE.md already carried the rule -- "grep for the
existing method first" -- and it did not reach the moment the runner was
written. Putting the proven runner on this list puts it in front of the
pre-flight that precedes the writing.)

(Sprint 20, F93: I built a four-option decision document about the SPECTRA
block without reading `docs/HARDWARE_REQUEST_B4.md`, whose line 89 already
stated that the 13 negative proxy edges are expected and "not a red flag for
B4", with the reason. It also already carried the tuned configuration's
measured per-fit costs. I searched `results.json`, found no SPECTRA rows, and
reasoned from absence -- CLAUDE.md's "don't state what an external system
contains without opening it", applied to my own repository. The decision I
presented rested on a misread figure, and a decision aid built on a wrong
premise is worse than none because it looks like diligence.)

## Defined-scope rule (team lead, 2026-08-30 -- binding)

Sprint scope is DEFINED, never additive: the team lead's selection list IS the complete scope. Items previously proposed, drafted, or carded are NOT in scope unless they appear in the selection. If an unselected item looks critical-path, raise it as a question during refinement; never plan it in by inference. Cards created for unselected items are closed as premature and recreated at the sprint that selects them.

## Planning inputs and outputs (Phase 3)

Inputs: sprint goal (1-2 sentences), refined candidates (BACKLOG_REFINEMENT.md format), velocity actuals. Outputs: SPRINT_N_PLAN.md (objective, tasks, quantifiable acceptance criteria, estimates in minutes, risk, model assignments), previous sprint's SUMMARY doc, one GitHub sprint card per task (template in .github/ISSUE_TEMPLATE/sprint_card.yml), draft PR updated.

## Card standards

- **Definition of Ready** (one line): scope clear, acceptance criteria quantifiable, estimate assigned, no unresolved blockers, priority set, owner named.
- **Task-level Definition of Done** (referenced, not copy-pasted): acceptance criteria met with evidence; tests green; results in results.json with evidence tags where applicable; docs updated in the same commit; committed with the issue number.
- Every card carries: Sprint number, Category, Priority, What/Why, Acceptance Criteria, Model Assignment + Complexity, Owner (team lead or Claude).
- Team-lead-owned cards (portal actions, external sends, approvals) are tracked like any other card; Claude verifies and records completion evidence but never executes them.

## Estimation

Minutes, from recorded actuals of comparable step-types; `[no-history]` + timebox where uncalibrated. Re-estimate after plan-to-branch-state verification findings (workflow 3.2.2.1/3.2.2.2). Record actuals at task completion; recompute at retro Category 3.

**Read `docs/VELOCITY_LOG.md` before writing any estimate, and add the
sprint's rows to it at the retrospective (IMP-7, Sprint 22 retrospective).**
For a card of a type the log has rows for, start from the median ratio of the
last three sprints for that type and say so on the card. For a research or
analysis card marked `[no-history]`, size the first decisive measurement, not
every branch: Sprints 21-22 ran such cards far below their estimates (see the log)
(Sprint 22: 980 minutes estimated, 256 recorded). The log stopped at Sprint 14
and nobody noticed for eight sprints; the retrospective step that adds the
rows is in `SPRINT_RETROSPECTIVE.md` step 7.

### The sprint total is DERIVED from the cards, never asserted in the plan (Sprint 17 improvement 1)

**Order of operations, and the order is the point:**

1. **Each card carries its own estimate**, written on the card during
   refinement, from that card's detailed scope.
2. **Dependencies between cards are stated on the cards**, because a
   dependency changes what can run in parallel and therefore what the sprint
   costs in elapsed time. A card that blocks another is not the same cost as
   one that does not.
3. **The total is COMPUTED from those card estimates and their dependencies,
   and recorded.**
4. **The plan is then written or updated FROM the recorded total.** The plan
   document reports the number; it does not originate it.

**A total typed into the plan document is not an estimate. It is a guess that
looks like an estimate**, and it has been wrong in two consecutive sprints:
Sprint 16's draft said 590 against an actual 585, and Sprint 17's said 605 and
716 against an actual 585 and 696. Both were caught only by summing the table
during the mandatory plan-to-branch-state verification, which is late.

Estimating before the cards are detailed is worse than useless: the number is
stale before it is written, because the detail that would change it does not
exist yet. Estimate the cards first, derive the total, then write the plan.

**When a card's estimate changes mid-sprint**, the recorded total is recomputed
and the plan updated, not left to drift. A plan whose total no longer matches
its own cards is reporting a number nothing owns.

### Runtime is estimated SEPARATELY from implementation (Sprint 8 improvement 1)

Any task that produces results by running over a dataset carries TWO numbers in
the plan's task table: **Est** (time to write the code) and **Runtime** (expected
wall-clock of the run itself, computed from the ACTUAL row count, not assumed
from a smaller run).

Sprint 8 Task C was estimated at 120 minutes, which covered writing the runner.
The run then consumed 84 minutes without finishing a single fold and was killed
by its own timeout. The cause was a KNN H-matrix build that is
O(n_train x n_query) at 495,902 rows. The task had been audited for protocol
compliance and never once sized for runtime: those are different questions and
only one was asked.

Rules:

- State the dominant cost and its complexity in the task row, e.g. "KNN H-build
  O(n_train x n_query), 495,902 x 56,746".
- **NAME the dominant term and show its measurement (Sprint 9 improvement 2).**
  This rule was FOLLOWED in Sprint 9 and the estimate still missed by 47x: 10
  minutes planned against 7.9 hours actual, per run, three times. The twins and
  the GBDTs were both sized from real fits, and the GAM twin was piloted
  specifically because it looked like the risk. What was never sized was the
  CVQBoost pool build -- 300 seconds of the 335 per cell, the single dominant
  term, simply not on the list of things being thought about.

  So "I estimated the runtime" is not the bar. The bar is naming which
  component dominates and showing the number: "pool build 300s of 335s per
  cell, measured on the real split". If you cannot say which component
  dominates, the sizing is not finished -- enumerate every step the task
  executes, not the ones that come to mind.
- If the runtime cannot be estimated, say `[unbounded]` and add a PILOT on a
  subsample as a preceding task. Never let an unsized run start.
- Any run expected to exceed 30 minutes must emit heartbeat progress to a file
  before it is launched, not after it worries someone.

### A card justified by a measurement must name what would disprove it (Sprint 8 improvement 2)

If a card's rationale rests on a measurement, the card states a **Premise
falsifier**: the specific observation that would show the premise is wrong. If
no such observation can be named, the premise is unverified and the card does
not start.

F36 is the worked counter-example, and it cost a full card. Its premise was that
the appendix wasted page space to table break-waste. Its dry run removed all
five tables and observed the document shrink to 3 pages, which was read as
confirmation. It could not have been anything else: removing tables removes
their content AND their space, so the document was always going to shrink. The
check could only confirm. Direct measurement later showed every page already
filled its text block, with zero free space anywhere.

A check that cannot fail is not evidence. Write the falsifier first, and if the
dry run cannot produce the failing observation, redesign the dry run.

**Show it can fire, at plan verification (Sprint 25 IMP-2).** For every
premise falsifier and acceptance threshold in the plan, 3.2.2.1 runs it once
on a **reference comparison where the premise should NOT hold**, using data
already on disk, and records the result in the plan's verification section:

- a comparison inside one family (two configurations of the same model, two
  seeds, the same arm twice), where any "effect" is noise; or
- the instance the experiment will actually be built on, checked for the
  property the falsifier needs (for an optimizer comparison: do the methods
  differ on it at all?).

If the reference also passes the threshold, the falsifier cannot separate the
premise from noise: redesign it before approval. If no data exists yet, the
plan says so and names the first run that will show it. Sprint 25 paid for
both cases: F113's 1-point oracle-gap falsifier also passed between two
XGBoost configurations (3.6 points), and F94's training-fold instances tied
for every method, so neither could have failed. Both were checkable from
files already on disk before approval.

**And show each term can fire, in the tests (Sprint 28 IMP-5).** A decision
rule with more than one term (`a and b`, `a or b`, a level test beside a
spread test, a gap measured from one of two baselines) gets one test per
term in which **only that term fails** (or, for `or`, only that term
passes), each proven red with `assert_can_fail`. A test where every term
fails at once cannot show that any one of them is checked. Where a term
cannot decide the outcome at the planned sample size, the plan and the
result document say so instead of keeping it as a check. A card's
acceptance criteria name the terms. Sprint 28 paid three times in one PR
review: F153's guide check (`ratio_ok and share == 1.0`) was tested only
with both parts failing; F151's range term could never decide at five
seeds, because a range above 0.10 forces the SD above its 0.03 bar; and
F152's bootstrap was tested only against itself, so its "no difference"
half could not fail.

**And write those tests in the commit that adds the rule (Sprint 29
IMP-1).** The per-term tests and their red proofs land in the same commit
as the rule, at Phase 4. Phase 5 then checks that this was done; it is not
where the tests are first written. Sprint 29 walked the gate at Phase 5
only: it found two rules there (92d89b6, a14c644), and the PR review found
eight more terms with no test after their commit (F166's bootstrap
rejection and both Bonferroni corrections, F158's Wilcoxon term and
off-split check, F160's order gate and resolution pass-through, F159's
budget derivation).

**And for a source-scan guard, name each way to reach the forbidden thing
(Sprint 32 i3).** A guard that reads source text for a forbidden call,
device or constant lists, in the card's acceptance criteria, every form
that reaches it: the direct call, a value held in a variable, a keyword
argument, an import, an alias. Each form gets a test that the guard
refuses it, and each allowed look-alike (a docstring, a data label) a
test that it is passed. Three sprints paid for a guard tested only against
the form its author wrote: Sprint 32's Dirac-3 rule (F181) missed a held
literal, a keyword and an import (PR #116 review); Sprint 31 i3, the
refusal gate missed two refusal forms; Sprint 28 IMP-2, a docstring was
read as a call.

### A verification sprint GENERATES work; budget for it (Sprint 13 improvement 2)

A sprint whose tasks are "check that X is true" produces a second body of work
the moment a check fails, and that work is invisible at planning time because it
is contingent on findings that do not exist yet.

Sprint 13 measured it. Tasks A to D were estimated at about 200 minutes and ran
close to that. The six approved document corrections, the A32 amendment, one
backout and two re-renders added roughly 60 minutes that no card carried. None
of it was scope creep: every item came from a check doing exactly its job.

Rule: any sprint whose scope is dominated by verification carries a stated
**30% findings allowance** on top of its task estimates, named in the plan rather
than absorbed silently. If the checks all pass, the allowance is returned and the
sprint finishes early, which is the good outcome and should be recorded as such.

### A WRITING sprint carries a sourcing allowance (Sprint 15 improvement 3)

The rule above covers sprints dominated by verification. Sprint 15 was dominated
by WRITING and generated the same shape of uncarded work, for a different
reason: prose makes claims, and every claim has to be traced to a source or
removed.

Sprint 15 measured it. Five claims were caught and corrected during writing --
two dataset details and a nationality written from background knowledge rather
than from the repository, an acronym expansion asserted as fact, and a
publication year taken from one vendor source while another disagreed. None had
a card. Each cost a research step, a rewrite, or both.

Rule: any sprint whose scope is dominated by producing prose that makes factual
claims carries a stated **30% sourcing allowance** on the writing estimate, named
in the plan rather than absorbed silently. Same discipline as the findings
allowance: if every claim sources cleanly, the allowance is returned and the
sprint finishes early.

## Risk assessment per sprint plan

Each plan lists its top risks with mitigation: for this project always consider hardware or credit budget (Criterion H), leakage, the challenge deadline (TBD), grant timing, and context/session continuity.
