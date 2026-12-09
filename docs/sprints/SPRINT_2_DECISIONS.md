# Sprint 2 Decisions

Each decision is written here in full before it is shown. A decision shown again is pasted from this file unchanged. Facts that change after asking go in a dated "Changed since asked" note below the original. The answer is recorded under the entry.

## D1. Sprint 2 scope (2026-12-01)

**What.** Refinement Pass 2 (Phase 8.4) for Sprint 2. This is Sprint 1 retrospective item i7, which the team lead deferred to this refinement. The backlog is in `docs/ALL_SPRINTS_MASTER_PLAN.md` "Next Sprint Candidates" (refined 2026-12-01). The calendar (`docs/SPRINT_PROCESS.md`) plans Sprint 2 = F15 and Sprint 3 = F16, F17, F18.

**Why it matters.** The deadline is December 2, 11:59 PM CT (December 3, 12:59 AM Eastern), about 37 hours after this was written. The cards left before submission (F15 to F24) total 635 estimated minutes. Sprint 1 took about 6.5 hours of wall clock for 200 estimated minutes, so at the same rate they need about 20 hours. F16 (the quantum approach ADR) needs no result from F15, and three later cards wait on it: F17 (the prototype), F19 (the advantage argument) and F21 (the roadmap). Taking F16 in Sprint 2 lets that path start one sprint sooner. Taking F15 alone keeps Sprint 2 shortest, but the quantum choice then waits a sprint.

**Options.**

1. Sprint 2 = F15 and F16 (about 155 minutes estimated: F15 110, F16 45). F16 runs while F15's feature runs compute. Proposed calendar after this, decided at each refinement: Sprint 3 = F17, F18, F21; Sprint 4 = F19, F20, F22; Sprint 5 = F23, F24. Kind: Prevention (the deliverables do not all land on the last day). Cost: about 155 minutes estimated; files: `experiments/src/` (baseline and provenance), one ADR, the Sprint 2 plan.
2. Sprint 2 = F15 only (about 110 minutes estimated). The calendar stays as planned: Sprint 3 = F16, F17, F18. Kind: Workaround (keeps the planned order and accepts that the quantum choice, the prototype and the slides bunch nearer the deadline). Cost: about 110 minutes estimated; files: `experiments/src/` and the Sprint 2 plan.
3. Sprint 2 = F15, F16 and F21 (about 185 minutes estimated). The roadmap content (judging question 3) exists after Sprint 2. Kind: Prevention. Cost: about 185 minutes estimated, over the 1 to 2 hour sprint target; files: as option 1 plus one roadmap document.

**Recommendation.** Option 1. F16 does not wait on F15, so the two can run together, and it unblocks three later cards. Option 3 adds F21 for 30 more minutes, but it takes Sprint 2 further over the time target. F21 fits in Sprint 3 beside F17, which is timeboxed.

**Answer.** None of the three options; the team lead's own selection (2026-12-01), verbatim: "Sprint 2 Scope should include the below items. Please complete sprint planning (/docs/sprint_planning.md) for the below items and present for approval." Items: F15, F16, F17, F18, F19, F3, F6, F7 (560 estimated minutes).

## D2. When the F16 ADR (the quantum approach) is approved (2026-12-01)

**What.** `docs/SPRINT_PLANNING.md` "ADR-first approach": an architectural or protocol-shaping decision gets an ADR approved by the team lead BEFORE implementation. F16 is that ADR: it picks the quantum lane, the SDK and the simulator, and F17 builds on it. The question is when the approval happens inside the auto-advance window.

**Why it matters.** The lane choice drives the prototype (F17), the benchmark (F18) and the advantage argument (F19), and the judges score that argument more than the score. Building F17 on a lane the team lead would not choose costs up to 120 minutes of rework. A stop for approval costs only the wait, and the plan puts F15 (110 minutes, independent of F16) right after F16, so work continues during the wait.

**Options.**

1. Claude writes the F16 ADR first (Task A), then stops once for its approval, shown as a decision with the lane options. F15 (Task B) runs while it waits; F17 starts only after the answer. Kind: Prevention (no implementation on an unapproved lane). Cost: the team lead's reading time, about 5 to 10 minutes; no Claude time lost while F15 runs.
2. Plan approval pre-approves the ADR if it meets its acceptance criteria (cited evidence, a named SDK and simulator, a runtime that fits). The team lead reviews it at Manual Validation. Kind: Workaround (saves one stop, but a rejected lane at Manual Validation means rework after F17, F18 and F19). Cost: no stop; up to about 230 minutes of rework if the lane is rejected late.

**Recommendation.** Option 1. The ADR-first rule exists for exactly this case, and the wait overlaps F15, so it costs no sprint time.

**Answer.** 1 (team lead, 2026-12-01). The team lead's full reply to D2, D3 and D4, verbatim: "d2. 1 d3. 1 d4. 1 no time limit, no warning, no question, just keep going """Claude raises a Class 3 question at the end of E if the time left is short"""". Read as the plan approval (Phase 3.7).

## D3. The shape of the results store for F6 (2026-12-01)

**What.** F6 adopts a results store. The candidate, ADR-0008 (`docs/adr/0008-results-store.md`, status "Proposed here", ported from hsbc-qfraud-phase2), is one append-only `results.json` file. Sprint 1 already writes one JSON file per result through `provenance.write_result` (`experiments/results/data_profile.json`), and the protocol and the tests cite that file.

**Why it matters.** F15, F17 and F18 write the first scored results in this sprint, and the slides cite them. The store shape decides where each result lands and what F6 ports. Changing it after the scored results exist means moving evidence files that the slides cite.

**Options.**

1. Keep one file per result (`experiments/results/<name>.json`, written by `write_result`). F6 amends ADR-0008 to that shape, ports `outcome_record` (per-row score hashes), `provenance.start` (resumable runs) and `device_store`, and adds a test that every result file carries the required blocks. Kind: Prevention (the results this sprint writes do not move later). Cost: within F6's 75 minutes; files: ADR-0008, `provenance.py`, two new modules, their tests.
2. Adopt ADR-0008 as ported: one append-only `results.json`. F6 also moves `data_profile.json` into it and changes `write_result`, `profile_data.py`, `docs/PROTOCOL_SPLIT.md` and its tests. Kind: Prevention (one store, as hsbc-qfraud-phase2 ran). Cost: about 30 more minutes and 5 more files, and F6 then has to run before F15 writes its result.

**Recommendation.** Option 1. Per-file results already work and are cited. The single store's main benefit in hsbc-qfraud-phase2 was hundreds of rows across many runs, and this entry will have a handful of result files before the deadline.

**Answer.** 1 (team lead, 2026-12-01; verbatim reply under D2).

## D4. Sprint 2 scope against the time left (2026-12-01, 11:00 PM Eastern)

**What.** The selected scope (D1 answer) is 560 estimated minutes (605 with the writing allowance). Sprint 1 ran at about 1.95 times its estimate in wall clock, mostly pre-push gate runs, so Sprint 2 needs about 18 to 20 hours. The deadline is December 3, 12:59 AM Eastern: about 26 hours from when this was written. After Sprint 2, the cards that produce and submit the deliverables remain: F20 (the deck, 120m), F21 (roadmap, 30m), F22 (README, 45m), F23 (pre-share review, 30m), F24 (submission, 30m): 255 estimated minutes, about 8 hours at the same rate. Neither the deck nor the submission is in Sprint 2. Changing approved scope is the team lead's decision (Class 3); Claude only shows the arithmetic.

**Why it matters.** At the measured pace, the selected scope plus the deliverable cards need about 26 to 28 hours of wall clock, with no time for sleep or approval waits, against about 26 hours. If the pace holds, the deck and the submission start with too little time left. F3, F6 and F7 (180 estimated minutes) protect evidence and teach; none is a deliverable, and CI's clean-tree step already catches what F3 guards.

**Options.**

1. Keep the selected scope in the planned order (A to E, then F, G, H). Claude raises a Class 3 question at the end of E if the time left is short. Kind: Workaround (the risk is seen later, when there are fewer choices). Cost: 560 minutes estimated (about 18 to 20 hours); F20 to F24 start about 6 to 8 hours before the deadline.
2. Sprint 2 = A to E (F16, F15, F17, F18, F19) plus F21 and F20 (the roadmap and the deck); F3, F6 and F7 go back to the backlog after F24. Kind: Prevention (a submittable deck exists at the end of Sprint 2). Cost: 530 minutes estimated (about 17 hours); the deck is drafted before the Discord format is posted (A3) and adapted when it is.
3. Sprint 2 = A to E (F16, F15, F17, F18, F19); F3, F6 and F7 go back to the backlog after F24; Sprint 3 = F20 to F24. Kind: Prevention (Sprint 2 ends in about 12 hours, and the team lead sees the quantum result before the deck is written). Cost: 380 minutes estimated (about 12 hours); Sprint 3 about 8 hours; a buffer of about 6 hours before the deadline.

**Recommendation.** Option 3. It keeps the most buffer, puts a sprint boundary (review and merge) between the evidence and the deck that cites it, and gives the Discord instructions (A3) time to arrive before the deck is built. Option 2 saves one sprint's overhead but builds the deck before the format is known.

**Answer.** 1, amended by the team lead (2026-12-01; verbatim reply under D2): the selected scope is kept, and the quoted part of option 1, "Claude raises a Class 3 question at the end of E if the time left is short", is struck: "no time limit, no warning, no question, just keep going". Claude executes A to H in order without a time-based question.

## D5. Approve the quantum approach, ADR-0014 (2026-12-01)

**What.** Task A (F16) wrote `docs/adr/0014-quantum-approach.md`. Per D2 option 1, F17 starts only after the team lead approves the lane. The ADR proposes the "quantum classifier for rare-event detection" lane, built as a second stage: the F15 XGBoost baseline scores every transaction; the transactions it ranks highest are re-scored by an SVM with an 8-qubit quantum fidelity kernel (Qiskit 2.6.2 statevectors, Qiskit Aer 0.18.4 for a finite-shot check, local only); and a classical control arm runs the same SVM with an RBF kernel on the same candidates. The second stage is fitted on validation-period candidates only.

**Why it matters.** The lane drives F17 (prototype), F18 (benchmark) and F19 (the advantage argument the judges score). The evidence says a quantum component has added nothing measurable on classical tabular data so far, and at 8 qubits the kernel is classically simulable, so the prototype cannot show an advantage itself; the ADR says so, and F19 must. What each lane gains: the kernel lane gives a measured comparison against a fair classical control inside the timebox; the optimization lane matches the "graph problem" framing but has no measurable comparison reachable in 120 minutes; the generative lane targets the imbalance directly but has the weakest evidence.

**Options.**

1. Approve ADR-0014 as written: the quantum-kernel second stage with the classical-kernel control. Kind: Prevention (F17 builds on an approved lane, with a fair control in the design). Cost: F17 as planned, 120 minutes; files: one new module and its tests, `experiments/requirements.txt`.
2. Choose the optimization lane instead: QAOA on a small QUBO for a suspicious-subgraph search around the stage-1 alerts (about 20 graph nodes on a simulator), with a classical exact solver as the control. Claude rewrites ADR-0014 to that lane before F17. Kind: Prevention. Cost: about 20 minutes to rewrite the ADR; F17 at risk of its 120-minute timebox, because scoring found subgraphs against F1 and PR-AUC needs a design the ADR does not have yet.
3. Choose the generative lane instead: a quantum circuit Born machine that generates illicit-like rows to augment training, with classical oversampling as the control. Claude rewrites ADR-0014 to that lane before F17. Kind: Prevention. Cost: about 20 minutes to rewrite the ADR; F17 within its timebox only with a coarse discretization of the features.

**Recommendation.** Option 1. It is the only lane with a measurable comparison against a fair classical control inside the F17 timebox, and the ADR keeps the optimization lane for the roadmap (F21).

**Answer.** 1 (team lead, 2026-12-01, verbatim: "d5. 1"). ADR-0014 accepted; F17 builds on it.

## D6. The fault-tolerance condition in the advantage argument (2026-12-02, Manual Validation V1)

**What.** `docs/slides/ADVANTAGE_ARGUMENT.md` says: "The proven kernel separation uses a feature map that runs Shor's algorithm, so it needs a fault-tolerant quantum computer (EDB: qml-svm-qke-learns-dlp-concept-class)." The team lead says this is false: the separation needs only correction for errors, which more shots and statistical analysis can give. The paper was read on disk (`D:\Data\Harold\EvidenceBasedDB\Papers\2020-10_Liu_A-rigorous-and-robust-quantum-speed-up-in-supervised.pdf`):
- Abstract, p. 1: "Our quantum classifier is a conventional support vector machine that uses a fault-tolerant quantum computer to estimate a kernel function."
- p. 4: the feature state "can be efficiently prepared on a fault tolerant quantum computer by a circuit U(x) which uses Shor's algorithm as a subroutine" (EDB: liu-feature-state-preparation-uses-shor-fault-tolerant).
- p. 6: the robustness the title names is to finite-sampling noise, "even when the quantum computer is fully error corrected": shot noise is modeled as additive error with variance 1/R for R shots.
So the paper separates two noise sources. More shots handle sampling noise, and the theorem covers that. Gate errors in a deep Shor circuit are a different source, and the paper assumes they are corrected. The store also holds evidence that error mitigation (statistical post-processing without error correction) costs a sampling overhead that grows exponentially with circuit depth (EDB: ehrlich-pec-unbiased-exponential-overhead) and with qubits and layers (EDB: tilly-error-mitigation-variance-exponential-in-qubits-and-layers, after Takagi et al.). It also holds the counterpoint that mitigation has given accurate results beyond brute-force simulation on pre-fault-tolerant hardware (EDB: fischer-error-mitigation-cited). That result was not for a Shor-sized circuit.

**Why it matters.** This is slide text the judges score. A claim that contradicts the abstract of the paper it cites is the easiest kind for an expert judge to catch. Keeping the claim and adding the distinction answers the team lead's point inside the slide.

**Options.**

1. Keep the condition and add the distinction. The bullet becomes: the proof assumes a fault-tolerant quantum computer for the Shor-based feature map (Liu et al. 2021, abstract and p. 4). It is robust to shot noise, which more shots reduce (p. 6), but not to gate errors. Error mitigation can stand in for error correction only at a sampling cost that grows exponentially with circuit depth (Ehrlich et al.; Tilly et al., after Takagi et al.), so a Shor-sized circuit is out of reach without error correction. The same wording goes to the QC-expert learning document. Kind: Prevention (the slide states what the source states, and names the shots-versus-gate-errors distinction a judge would test). Cost: about 10 minutes; files: `docs/slides/ADVANTAGE_ARGUMENT.md`, the QC-expert learning document.
2. Rewrite the condition as stated in V1: the separation needs error correction or mitigation, which more shots and statistical analysis of the results can give. Kind: Workaround (it changes the wording, but the cited paper's abstract says otherwise). Cost: about 5 minutes; same two files.

**Recommendation.** Option 1. The paper's abstract names a fault-tolerant quantum computer, and the shot-noise robustness on p. 6 is stated for a machine that is already error corrected. Option 2 would put a claim on the slide that the cited source contradicts.

**Options per the answer.** None depend on another decision.

**Answer.** 1 (team lead, 2026-12-02, verbatim: "updated: d6. 1 d7. 2"). Done as Sprint 2 Task J.

## D7. How the advantage argument cites its sources, and where else the change goes (2026-12-02, Manual Validation V1)

**What.** In V1 the team lead asked that each `EDB: <id>` citation be traced to the actual paper, which should be on disk and pointed to by EvidenceBasedDB, and that the paper be referenced. All 8 ids in the argument resolve to a source whose local file exists (`paper_fields.access`): Cerezo et al. 2023 (two claims), Grossi et al. 2022, Herman et al. 2023, Liu et al. 2021, Gómez et al. 2026, Bhalgami 2026, and the qubit-lab.ch evidence page (a web page, saved locally). Reading the papers found three content errors, which are fixed whatever the answer here:
- The sample-efficiency bullet misuses Cerezo et al. (Section IV.B, p. 9). Their provable sample-complexity advantage is for data from quantum experiments (quantum sensor and memory). For data "of a purely classical origin" they state "there is no known exponential advantage", a polynomial advantage is "reasonable to expect", and a quadratic one is provable, likely with impact once fault-tolerant machines exist. The bullet is rewritten to say that (EDB: cerezo-no-known-exponential-advantage-classical-data).
- Two concentration claims cite second-hand records ("as cited by" Bhalgami and Gómez et al.). The primary paper, Thanasilp et al. (arXiv:2208.11060), has its own record and a local file, so it is cited directly.

**Why it matters.** A judge can check a named paper; a store id alone means nothing to them. The three learning documents and ADR-0014 cite the same way, and the QC-expert document repeats the fault-tolerance claim (D6), so changing only the slide leaves them inconsistent.

**Options.**

1. The argument only. Each claim cites the paper inline (author, year, section and page), and a References section at the end lists each paper in full (authors, title, venue, arXiv id and DOI) with its EDB id for traceability. Local file paths are not printed, because the slide text is outward and the paths are private. Kind: Workaround (the learning documents and ADR-0014 keep id-only citations). Cost: about 25 minutes; one file.
2. Option 1, plus the three learning documents and ADR-0014: each outside claim names its paper (author, year, section and page) beside its existing EvidenceBasedDB id and grade, which their guard checks. Kind: Prevention (one citation style everywhere the same sources appear). Cost: about 45 minutes; five files, plus a guard rerun.

**Recommendation.** Option 2. The QC-expert document already repeats the fault-tolerance claim. The learning documents feed the deck later, so fixing them now stops the id-only style from spreading.

**Options per the answer.** None depend on another decision.

**Answer.** 2 (team lead, 2026-12-02, verbatim: "updated: d6. 1 d7. 2"). Done as Sprint 2 Task J.


## D8. Which branch the judges see (2026-12-02, 9:20 PM Eastern, before submission)

**What.** The repository's default branch is `develop`. Everything the judges need is only on `feature/20261201_Sprint_2`: the "For judges" README, the deck, the argument, the roadmap, F27 to F33 and `docs/SUBMISSION.md`. It reaches `develop` only through PR #18, which is a draft and has not had its Phase 6 review. A judge who opens the shared repository sees Sprint 1's state. CI on the branch head `482690d` was still running at 9:20 PM.

**Why it matters.** The prototype is a judged deliverable. If the judges open the wrong branch, they see no deck, no results after F18 and a README that says the challenge facts are TBD.

**Options.**

1. Name the branch in the submission: give the judges `https://github.com/kimmeyh/qbraid2026illicithkimmey/tree/feature/20261201_Sprint_2` as the prototype link. No merge and no review is skipped. Kind: Workaround (a judge who opens the repository root still sees `develop`). Cost: none for Claude; one line in the submission.
2. Option 1, and Claude also tags the branch head as `submission-2026-12-02` and pushes the tag, so the judged state cannot move. The link becomes `https://github.com/kimmeyh/qbraid2026illicithkimmey/tree/submission-2026-12-02`. Kind: Prevention (the judged commit is fixed and named, which F24 needs anyway). Cost: about 2 minutes; one tag; `block_frozen_history_rewrite.py` gains the tag in a later commit.
3. The team lead merges PR #18 into `develop` tonight, without the Phase 6 review, after CI is green. Claude marks it ready first. Kind: Workaround (it skips the review the process requires). Cost: about 5 minutes of the team lead's time; Phase 6 runs after the merge.

**Recommendation.** Option 2. It shows the judges the right state through a link that cannot change, it keeps the review, and the tag is what F24 needs to record the submitted commit. Option 3 skips the review to fix something a link already fixes.

**Options per the answer.** None depend on another decision.

**Answer.** None of the numbered options (team lead, 2026-12-03, verbatim: "d8. plan on the branch being main as I will merge to develop and then to main after you make the changes. We were given a 1 day extension."). The judges see `main`. The team lead merges PR #18 into `develop`, then `develop` into `main`, after Claude's changes are pushed; this is the team lead's choice to merge before the Phase 6 review, and Phase 6 runs after it. The prototype link is `https://github.com/kimmeyh/qbraid2026illicithkimmey/tree/main`. The F24 tag goes on `main`'s merge commit, with the submission date in its name. The deadline is now December 3, 11:59 PM CT (December 4, 12:59 AM Eastern), on the team lead's statement; the Discord was not read by Claude.

## D9. The employer name in the confidentiality scanner (2026-12-02, 9:20 PM Eastern, before submission)

**What.** The pre-share review (F23) found that `scripts/confidentiality_scan.py` names the team lead's employer in plain text, as one of its patterns, and four test fixtures in `experiments/src/test_confidentiality_scan.py` repeat it. Both have been tracked since the first commit (`6c1c293`, carried over from hsbc-qfraud-phase2). Sharing the repository shows them to the judges. Removing them now does not remove them from git history, which the judges can also read.

**Why it matters.** Whether an employer name may be shown to the judges is the team lead's call. Any change made tonight is only partial, because history keeps the text.

**Options.**

1. Share as is. Kind: Workaround (nothing changes). Cost: none.
2. Claude moves the pattern into the gitignored `.secrets-patterns.txt` (the scanner already reads it), and replaces the fixtures' employer name with a placeholder that the test plants in its own patterns file. History keeps the old text. Kind: Prevention for new readers of the current files; history unchanged. Cost: about 15 minutes; two tracked files plus the local patterns file; a gate run and a push before the submission link is sent.

**Recommendation.** Option 1, unless the team lead does not want the name shown at all. Option 2 hides it only from a reader who does not open the history, and it changes a guard and its tests 3 hours before the deadline.

**Options per the answer.** None depend on another decision.

**Answer.** Conditional (team lead, 2026-12-03, verbatim: "d9 If it is Kimmey Consulting, LLC then that is OK."). The condition is not met: the pattern at `scripts/confidentiality_scan.py` line 41, and its four fixtures in `experiments/src/test_confidentiality_scan.py`, name a different company. Nothing is changed on this answer; the follow-up is D10.

## D10. Remove the employer name before the judges read the repository (2026-12-03, 8:50 AM Eastern, follows D9)

**What.** D9 was answered "OK if it is Kimmey Consulting, LLC". It is not: the scanner pattern and four test fixtures name a different company, in plain text, on every branch since the first commit (`6c1c293`). D8 is answered: the judges read `main`. `block_frozen_history_rewrite.py` blocks a force-push, so the history of this repository cannot be cleaned. This entry does not write the name, so that it is not repeated in a tracked file.

**Why it matters.** With D8's answer, every judge who opens `scripts/confidentiality_scan.py` on `main` reads the name. A change to the current files removes it from that view only; `git log -p` on those two files still shows it. Only a repository without this history removes it from every view.

**Options.**

1. Share as is. The name stays in the current files and in history. Kind: Workaround (nothing changes). Cost: none.
2. Remove it from the current files. Claude adds `.employer-patterns.txt` to `.gitignore` (checked with `git check-ignore` before the file is written), writes the pattern into that local file, and makes the scanner read it, as it already reads `.secrets-patterns.txt`. The four fixtures use the placeholder `acme-employer`, which the test plants in its own patterns file. History keeps the name. Kind: Prevention for the current files; history unchanged. Cost: about 20 minutes; `scripts/confidentiality_scan.py`, `experiments/src/test_confidentiality_scan.py`, `.gitignore`, one local file; one gate run and a push, before the team lead merges.
3. Option 2, and after both merges Claude creates the private repository `kimmeyh/qbraid2026illicit-submission` with one commit that holds `main`'s tree and no history, and the judges get `https://github.com/kimmeyh/qbraid2026illicit-submission` in place of D8's `main` link. This repository keeps its history and stays the working repository. Kind: Prevention (no view shows the name). Cost: about 30 minutes; one new private GitHub repository; the team lead gives the judges access to it in place of this one.

**Recommendation.** Option 3. D9's answer says the name may be shown only if it is the team lead's own company, and option 3 is the only one where no reader can find it. The one-day extension pays for the 30 minutes. Option 2 alone leaves the name one command away.

**Options per the answer.** Written for D8's answer (`main`). Option 3 replaces that link; options 1 and 2 keep it.

**Origin of the name (found 2026-12-04, read-only in hsbc-qfraud-phase2).** The name entered hsbc-qfraud-phase2 in `b4e3ae7` (2026-08-30), in a sponsorship email draft. The scanner pattern was added in `d9d7dad` (2026-09-04, PowerShell) and converted to Python with the test sentence in `50a787d` (2026-09-17). This repository received both in `6c1c293` and `6553a86`. It is a guard copied from the earlier project, not a statement about this entry's registration.

**Answer.** None of the numbered options (team lead, 2026-12-04, verbatim: "hsbc is all based on \"Kimmey Consulting, LLC\" as a personal submission. Can you change the name everywhere in this repo to \"Kimmey Consulting, LLC\""). The name in the current files is replaced; how the scanner rule changes is D11. History keeps the old name; option 3 stays available if the team lead asks for it.

## D11. What the scanner's employer-name rule matches after the rename (2026-12-04, 8:57 AM Eastern, follows D10)

**What.** The team lead asked for the old name to become "Kimmey Consulting, LLC" everywhere in this repository, and for the title slide to carry "Harold Kimmey · Kimmey Consulting, LLC" (done in the same session). The scanner's rule `("Employer name", r"(?i)<old name>")` marks any file that contains the name as HIGH, which means "must not leave the repository". If that rule matches "Kimmey Consulting", the scanner marks the title slide, `docs/slides/DECK.md` and this entry's own submission text as leaks.

**Why it matters.** The pre-share review (F23) runs this scanner on the outward documents before the link is sent. A rule that fires on the entrant's own name gives a HIGH on every run, and a reviewer learns to ignore HIGH findings. This entry is a personal submission from Kimmey Consulting, LLC, so there is no employer name to keep out.

**Options.**

1. Rename literally: the rule matches `(?i)kimmey\s+consulting`, and the four fixtures read "Our team at Kimmey Consulting, LLC built this." The F23 review then reports the cover slide and `DECK.md` as HIGH, and each review notes them as expected. Kind: Workaround. Cost: about 10 minutes; `scripts/confidentiality_scan.py`, `experiments/src/test_confidentiality_scan.py`; one gate run.
2. Retire the employer-name rule. The fixtures keep the same single-line, multi-line and UTF-16 cases, now carrying the runtime-assembled API token the file already uses, which stays HIGH; the docstrings name no company. The "Employer repo/remote" rule stays. The old name leaves the current files and "Kimmey Consulting, LLC" is never flagged. Kind: Prevention (no rule fires on the entrant's own name, and no company name sits in a guard). Cost: about 20 minutes; the same two files; one gate run.

**Recommendation.** Option 2. A rule that fires on the entrant's own name on every review trains the reviewer to skip HIGH findings, which defeats the scanner. Option 2 keeps every regression case the fixtures exist for.

**Options per the answer.** None depend on another decision.

**Answer.** 2 (team lead, 2026-12-04, verbatim: "d11. 2"). Done as Sprint 2 Task Y (#35): the rule is retired, the fixtures carry the runtime-assembled token, a case asserts the entrant's company name scans clean (proven red by re-adding a matching rule), and the outward-document test also scans `docs/slides/DECK.md` and the title slide. The old name is in no tracked file; git history keeps it.

## D12. Trust a real QPU listed at 0 credits? (2026-12-04, 11:00 AM Eastern)

**What:** the device price list (`experiments/f25/qbraid_devices_2026-12-04.csv`) lists six `openquantum:` QPUs (IBEX Q1, Forte 1, Forte Enterprise, Emerald, Garnet, Cepheus-1-108Q) at 0 credits per task, shot and minute. The same machines through `aws:` cost 30 credits a task plus a per-shot price. The team lead's permission covers "qbraid devices that have 0 cost".

**Why it matters:** a real QPU at 0 is more likely billed somewhere else (an Open Quantum account, or a price qBraid does not show) than free. This is unverified: no source checked. If Claude trusted the 0, it could send real-hardware jobs with no approval. Task AB already refuses them; this decision sets whether that stays.

**Kind:** option 1 Prevention; option 2 Workaround.

**Cost:** option 1 none (done). Option 2: 10 minutes to remove the check; unknown billing risk.

**Recommendation:** 1. A price of 0 is a claim from a catalog, not a bill. Only simulators get the free path; any QPU, at any listed price, stays under Criterion H.

**Options:**

1. Keep it: `--require-free` passes only simulators priced at 0. Any QPU needs the team lead's per-block approval.
2. Remove it: Claude may run any device listed at 0, QPUs included.

**Answer (2026-12-04, 11:10 AM Eastern), verbatim:** "q12. test it with a few shot item and determine the cost from the output (I am assuming any result has the total cost in credits) on each of the free hardware. If they are really free then we can consider them free and use them. You can send to any free hardware without approval. Still willing to run Garnet, but with my approval first."

Read as: neither option as written. Task AD sends one small job to each device listed at 0 credits, reads the cost qBraid reports on the job, and commits the measured costs. A device whose measured cost is 0 counts as free; Claude may then use it without approval. Until a device's measured cost is committed, the simulator-only rule from Task AB stays. Garnet (`aws:iqm:qpu:garnet`) needs the team lead's approval first.

## D13. A Garnet-noise rehearsal before the paid Garnet run (2026-12-04, 11:00 AM Eastern)

**What:** the recommended device is `aws:iqm:qpu:garnet` (ONLINE, 20 qubits, 1,750 credits for F25's 10 tasks and 10,000 shots; the team lead has 2,000). The free `qbraid:qbraid:sim:qir-sv` run is noiseless (MAD 0.0037, signal survives), so it proves the code and the job path, not that the signal survives Garnet's noise. The catalog has no free IQM emulator. A free noisy rehearsal is a local Aer run with IQM's published Garnet noise model and its qubit layout (IQM's Qiskit package ships a fake Garnet backend: unverified until installed and checked).

**Why it matters:** 1,750 of 2,000 credits buys one Garnet run and no rerun. F25's circuits are 135 deep before transpiling, and Garnet's square-lattice layout adds SWAP gates, so the noise may dominate. A rehearsal predicts that at 0 credits, and the paid run can be dropped or changed if it says "noise dominates".

**Kind:** option 1 Prevention; option 2 Workaround; option 3 Workaround.

**Cost:** option 1: about 30 minutes, 0 credits, 3 files (`hardware_kernel.py` gets a `--backend fake-garnet`, its test, the result file). Option 2: 0 minutes, risk of 1,750 credits on a run that only shows noise. Option 3: AWS DM1 density-matrix simulator, 7.5 credits a minute, needs a hand-built noise model that is not Garnet's.

**Recommendation:** 1. It is the closest free match to the hardware, and it makes the pair: noiseless qir-sv (done) shows the circuits are right; noisy fake Garnet shows what Garnet should give. The paid Garnet run then stays a separate approval with call count and cost.

**Options:**

1. Add Task AC: install IQM's Qiskit package in `C:\venvs\qbraid-f25` and `.venv`, add `run --backend fake-garnet` (local Aer with the Garnet noise model and layout, 10 tasks, 10,000 shots), score it into its own result file. Claude runs it (local, no qBraid call). Garnet is asked for only after that score.
2. No rehearsal: ask for the Garnet run (1,750 credits) now.
3. Rehearse on AWS DM1 with a generic noise model (credits per minute, not free; needs its own approval).

**Answer (2026-12-04, 11:10 AM Eastern):** "d13. 1". Task AC is added.

## D14. The paid Garnet run after the Garnet-noise rehearsal (2026-12-04, 11:30 AM Eastern, follows D13)

**What:** the rehearsal (`experiments/results/hardware_kernel_f25_fake_garnet.json`, IQM's Garnet noise model, 0 credits) passes the F25 rule: "signal survives". The pass comes from the four diagonal circuits. Each is U(x) then U(x) inverse, which the compiler cancels to depth 3, so they read about 0.8 (readout error only). The six off-diagonal circuits compile to depths up to 681 on Garnet's layout. They read 0.003 to 0.017 against exact values of 0.076 to 0.714, near the fully depolarized 1/256. The off-diagonal entries are the kernel's information, and in the model they are gone.

**Why it matters:** the Garnet run (`aws:iqm:qpu:garnet`, 10 tasks, 10,000 shots, 1,750 of the team lead's 2,000 credits, no rerun possible) would most likely give a "signal survives" verdict carried by circuits that test nothing. Reported as it stands, that result would mislead. The model is IQM's static calibration, not today's Garnet: the real device can be better or worse (unverified).

**Kind:** option 1 Prevention; option 2 Workaround; option 3 Prevention.

**Cost:** option 1: about 45 minutes, 0 credits, a new card committed before any run, then a second free rehearsal; the paid run is asked for again only if the off-diagonal entries survive the model. Option 2: 1,750 credits, a result whose verdict the rehearsal already predicts. Option 3: 0 minutes, 0 credits; the entry reports the noiseless qBraid run and the Garnet-noise rehearsal.

**Recommendation:** 1. The rehearsal did its job: it found that the circuit, not the device, decides the result. A shallower circuit judged on its off-diagonal entries is the only version worth 1,750 credits. If the shallower circuit also fails in the model, option 3 follows at no cost.

**Options:**

1. Hold the Garnet run. Add card F34: the F25 check with the ZZ map at 1 repetition instead of 2 (about half the depth), and a rule judged on the six off-diagonal entries only (their MAD below their fully depolarized MAD). Commit F34 before any run, rehearse it on the Garnet noise model (0 credits), and ask for the Garnet run only if F34 passes there.
2. Run F25 on Garnet as it stands: 10 tasks, 10,000 shots, 1,750 credits, after the team lead's go-ahead.
3. No Garnet run. Report the noiseless qBraid result and the Garnet-noise rehearsal, with the off-diagonal finding.

**Answer (2026-12-04, about 12:20 PM Eastern):** "q14. 1". Card F34 is added to the master plan and committed before any F34 run; Task AE builds and rehearses it.

## D15. Run F34 on IQM Garnet (1,750 credits)? (2026-12-04, about 1:20 PM Eastern, follows D14)

**What:** card F34's gate to the paid run is met. On IQM's Garnet noise model (`experiments/results/hardware_kernel_f34_fake_garnet.json`, 0 credits) F34 gives "signal survives": off-diagonal MAD 0.479 against the fully depolarized 0.532. The off-diagonal ranks are kept (Spearman 0.943), but every value is about a tenth of its exact value, and the diagonal mean is 0.112. The noiseless falsifier passes (off-diagonal MAD 0.0127, `hardware_kernel_f34_aer.json`). The run: `aws:iqm:qpu:garnet`, 10 tasks, 10,000 shots, 1,750 credits at the 2026-12-04 price (30 per task, 0.145 per shot), of the team lead's 2,000.

**Why it matters:** this is the only result no simulator can give: whether a real device keeps the kernel's ranking. The margin in the model is narrow (0.479 against 0.532), and the model is IQM's static calibration, not today's Garnet, so the real run can land on either side of the rule (unverified until run). Both outcomes are reportable, because F34's rule was committed before any run. The cost is 87.5 percent of the credits, and no rerun is possible after it.

**Kind:** option 1 Workaround (spends the credits once, under the committed rule); option 2 Prevention (keeps the credits).

**Cost:** option 1: 1,750 credits, about 15 minutes of Claude's time, and an unknown queue wait. Option 2: 0 credits, about 10 minutes to report the two rehearsals.

**Recommendation:** 1. The card's gate, set before any run, is met, and a real-device answer under a preregistered rule is worth more than a third simulation. Claude runs it with the key in `.env`, reads the live price and the qBraid quote first, and stops without sending if either is above 1,750 credits.

**Options:**

1. Run F34 on `aws:iqm:qpu:garnet` now: `hardware_kernel.py run --reps 1 --device aws:iqm:qpu:garnet --run --confirm-tasks 10 --confirm-shots 10000`, 10 tasks, 10,000 shots, at most 1,750 credits (stop without sending if the live price or quote is higher). Claude runs it, scores it under F34's rule and commits it.
2. No Garnet run. Report F34's noiseless and Garnet-noise results, with the narrow margin, as the hardware finding.

**Answer (2026-12-04, about 2:55 PM Eastern):** 1. Run F34 on `aws:iqm:qpu:garnet`, at most 1,750 credits.

## D16. The Garnet run waits one job at a time (2026-12-05, about 10:30 AM Eastern, follows D15)

**What:** the F34 run on `aws:iqm:qpu:garnet` sent its first job (pair00, `aws:iqm:qpu:garnet-9162-qjob-6b13961dcfa2bca9120316a1`) at about 3:00 PM on 2026-12-04. At 11:51 PM and again at 10:27 AM on 2026-12-05 it was QUEUED at queue position 10. `run_qbraid` sends a job only after the previous one has its result, so the 9 jobs not yet sent each join the back of the queue in turn.

**Why it matters:** at this pace, 10 jobs in turn can take many days. Sending all 10 now puts them in the queue together, so the run waits about one queue time, not ten. The cost stays the same (at most 1,750 credits, 2026-12-04 quote). Why the queue does not move is unverified: qBraid shows only the position.

**Kind:** option 1 Workaround (keeps the run as it is); option 2 Prevention (every later device run sends its jobs together); option 3 Workaround (stops the run).

**Cost:** option 1: 0 minutes now, days of wait. Option 2: about 30 minutes: `run_qbraid` sends every job not yet sent (the device store records each ID at send, as now), then collects the results; a test with a fake device; CHANGELOG; the running process is stopped and restarted, and it fetches pair00 by its recorded ID instead of sending it again. At most 1,750 credits, as approved in D15. Option 3: cancel pair00, about 5 minutes; whether a canceled queued job costs credits is unverified (qBraid normally charges when a job runs).

**Recommendation:** 2. Same jobs, same cost and the same guard against a second send, and the wait is about one queue time instead of ten.

**Options:**

1. Keep the run as it is: one job at a time, starting with pair00.
2. Change `run_qbraid` to send all 9 remaining jobs now and then collect all 10 results; restart the run, which fetches pair00 by its recorded ID. At most 1,750 credits in all.
3. Cancel pair00 and stop F34 on Garnet. Report F34's two simulator results as the hardware finding.

**Answer (2026-12-05, about 10:40 AM Eastern):** 2. Send the 9 remaining jobs together, then collect all 10; restart fetches pair00 by its recorded ID.

**D16 changed since asked (2026-12-05, about 11:10 AM Eastern):** pair00 was sent at 11:42 PM on 2026-12-04, not about 3:00 PM (its intent record: sending 23:42:04, sent 23:42:06, local time). The run started at about 3:00 PM; why the send came about 8.7 hours later is unverified (the run printed nothing between the device status line and the job line). So at the 11:51 PM reading pair00 had been queued about 9 minutes, not 9 hours, and at 10:27 AM about 10.75 hours. The answer and its option are unchanged.

**Team lead direction after D16 (2026-12-05, about 8:10 PM Eastern), verbatim:** "Lets cancel all the Garnet runs as anything that doesn't move even on position in a queue is unreliable and I couldn't use it again." All 10 F34 jobs on `aws:iqm:qpu:garnet` were canceled; the outcome per job is in `experiments/f25/garnet_f34_canceled.json`.

## D17. The next device for F34 after Garnet (2026-12-05, about 8:15 PM Eastern, follows D16)

**What:** the team lead asked which hardware or simulator to use next. From the 2026-12-04 price list (`experiments/f25/qbraid_devices_2026-12-04.csv`), for F34's 10 tasks and 10,000 shots: the only gate-model QPU under 2,000 credits besides Garnet is `aws:rigetti:qpu:cepheus-1-108q` (Rigetti Cepheus-1-108Q through AWS), 725 credits (30 per task, 0.0425 per shot), listed UNAVAILABLE that day. `aws:iqm:qpu:emerald` is 1,900 and was OFFLINE. `aws:quera:qpu:aquila` is analog and cannot run F34's gate circuits. `aws:aqt:qpu:ibex-q1` (23,800) and the IonQ Forte devices (80,300) are far above the credits. `rigetti:rigetti:qpu:cepheus-1-108q` bills 12,000 per minute. The `openquantum:` QPUs listed at 0 need a linked Open Quantum account, which bills on its side (its prices unverified). The free simulators (`qbraid:qbraid:sim:qir-sv`, `ionq:ionq:sim:simulator`, the QPerfect MIMIQ pair) are noiseless and would only repeat the falsifier that already passed.

**Why it matters:** Garnet's queue did not move for at least 20 hours, so a device's queue must be measured before the full run is paid for. A 1-task probe on Cepheus costs 34.25 credits at the 2026-12-04 price (30 + 100 x 0.0425) and shows whether the queue moves. F34's rehearsal was on IQM's Garnet noise; Cepheus has different gates and noise, so a Cepheus result is not covered by that rehearsal (a Rigetti noise model is not in this repository; building one from published calibration data is unverified work).

**Kind:** option 1 Prevention (measures the queue before the full spend, for this and later device runs); option 2 Workaround (ends the hardware attempt).

**Cost:** option 1: 0 credits for the live status, price and quote; then, only if Cepheus is ONLINE and the price is unchanged, 34.25 credits for one F34 job (pair00, 100 shots), about 20 minutes of Claude's time plus its queue wait. The full Cepheus run (725 credits) is a later decision with its own approval. Option 2: 0 credits, about 10 minutes.

**Recommendation:** 1. It is the only affordable gate-model QPU left, and 34.25 credits buys a measured answer about its queue before 725 are committed.

**Options:**

1. Check `aws:rigetti:qpu:cepheus-1-108q` now (status, price and quote, 0 credits). If it is ONLINE and the price is still 30 per task and 0.0425 per shot, send one F34 pair00 job of 100 shots (34.25 credits) and report its queue position over time and its result. Stop without sending otherwise.
2. No more hardware. Report F34's noiseless and Garnet-noise results, with the narrow margin and the canceled Garnet run, as the hardware finding.

**Answer (2026-12-05, about 8:35 PM Eastern):** 1. Check Cepheus; if ONLINE at the same price, send one F34 pair00 job of 100 shots (34.25 credits).

## D18. Run F34 in full on Rigetti Cepheus (725 credits)? (2026-12-05, about 8:55 PM Eastern, follows D17)

**What:** the D17 probe (`experiments/f25/cepheus_queue_probe.json`) sent one F34 pair00 job of 100 shots to `aws:rigetti:qpu:cepheus-1-108q` at 8:39 PM. It was INITIALIZING at 8:39 and COMPLETED at the 8:49 reading, cost 34.25 credits (qBraid's result), and read P(all zeros) 0.93 against the exact 1. The full F34 run is 10 tasks and 10,000 shots: 725 credits at the 2026-12-05 price (30 per task, 0.0425 per shot).

**Why it matters:** Cepheus's queue moved in under 10 minutes, where Garnet's did not move in 20 hours. A full run gives F34 its real-device answer, judged by the rule committed before any run (off-diagonal MAD below 1/256's depolarized MAD). Two limits: (1) F34's noise rehearsal was on IQM Garnet's model, not on Cepheus; no Rigetti noise model is in this repository. (2) The 0.93 is a diagonal circuit, U(x) followed by its inverse; a compiler can cancel it to almost nothing, so it may show only readout error and does not predict the off-diagonal entries (unverified; F34 judges the off-diagonal entries only, so its verdict does not use it).

**Kind:** option 1 Workaround (spends the credits once, under the committed rule); option 2 Prevention (keeps the credits).

**Cost:** option 1: 725 credits, about 20 minutes of Claude's time plus the queue wait. Option 2: 0 credits, about 10 minutes.

**Recommendation:** 1. The queue is measured, the cost is less than half of Garnet's, and the rule was committed before any run, so either outcome is reportable.

**Options:**

1. Run F34 on `aws:rigetti:qpu:cepheus-1-108q` now: `hardware_kernel.py run --reps 1 --device aws:rigetti:qpu:cepheus-1-108q --run --confirm-tasks 10 --confirm-shots 10000`, 10 tasks, 10,000 shots, at most 725 credits (stop without sending if the live price or quote is higher). Claude scores it under F34's rule and commits it.
2. No full run. Report F34's two simulator results, the canceled Garnet run and the Cepheus probe as the hardware finding.

**Answer (2026-12-08, about 6:10 PM Eastern):** 1. Run F34 on `aws:rigetti:qpu:cepheus-1-108q`, at most 725 credits.

## D19. Update the explanation documents with the Cepheus result? (2026-12-08, about 8:15 PM Eastern)

**What:** the team lead asked which explanation documents should carry the F34 Rigetti Cepheus result (`experiments/results/hardware_kernel_f34_aws_rigetti_qpu_cepheus-1-108q.json`: "signal survives" by 0.009, off-diagonal MAD 0.5229 against 0.5319; off-diagonal values 1 to 4 percent of exact; Spearman 0.667). Five documents still describe the hardware check as not yet run:
- `docs/slides/ROADMAP.md` lines 16 and 28: "A hardware check is ready to run on qBraid", and the Stage 2 go rule with no result.
- `docs/slides/DECK.md` line 88: "a 10-circuit qBraid kernel check is ready (its simulator check passed)".
- `README.md` line 48: names only F25 and its steps; no F34 and no result.
- `docs/adr/0014-quantum-approach.md` line 31: "qBraid: not a dependency in Sprint 2 ... added when a hardware run (F25, HOLD) is approved".
- `docs/SUBMISSION.md` lines 28 to 54: F25 steps for the team lead; since F24 is not submitted, it is the run guide only.
Not changed: `docs/sprints/SPRINT_2_RETROSPECTIVE.md` is a dated record ("No metered run was made by Claude" was true when written); the Sprint 2 summary, when written, carries the result.

**Why it matters:** a reader of the roadmap or deck now gets a stale, more hopeful picture: "ready to run" where the run is done and the signal is close to the noise floor. The roadmap's own stop rule ("hardware values at the depolarized level ... wait for better hardware") is now the closest description of the result.

**Kind:** option 1 Prevention (the documents match the evidence); option 2 Workaround (leaves them stale).

**Cost:** option 1: about 30 minutes, 5 files, docs only (each number cited to the result file; the ADR gets a dated note below its decision, not an edit of it). Option 2: 0 minutes.

**Recommendation:** 1. The roadmap and deck are the documents a reader opens first, and both now say the opposite of the evidence's state.

**Options:**

1. Update the 5 documents: ROADMAP.md and DECK.md state the F34 Cepheus result and that it sits just above the depolarized level; README.md adds F34 beside F25 with both result files; ADR-0014 gets a dated note that qBraid became a dependency for the device runs; SUBMISSION.md's steps name F34 (`--reps 1`) and the send-together run.
2. Leave them as they are.

**Answer (2026-12-08, about 8:20 PM Eastern):** 1. Update the 5 documents.
