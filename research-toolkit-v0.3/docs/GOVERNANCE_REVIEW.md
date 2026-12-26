# Governance evaluator workflow
This is a blank review scaffold for the existing frozen COAIGF specification, **not** a substitute or public reconstruction of the normative rulebook. The author must verify the exact authorized version and rule identifiers and share only material cleared for external review.
1. Confirm authorization to use the rulebook, scope and research ethics/consent requirements.
2. Choose realistic scenarios, screen for ambiguity, and freeze scenario IDs before review. The 192 artificial stimuli are not the existing frozen blind benchmark and have no correct labels.
3. Give reviewers the same authorized specification and blinded case set. Do not instruct them which tier to choose.
4. Use the blank CSV in results/ (or blank_template). Record scenario ID, anonymous reviewer code, version, tier A–E, cited rule IDs, rationale, authority and uncertainty note.
5. Validate with Review.validate(known_scenarios, expected_version, authorized_rules). If the authorized rule list is not supplied, only record shape/version/ID checks occur, not normative validation.
6. compare_reviewers accepts completed, permissioned independent review CSVs; checks unique scenario IDs, distinct reviewer IDs, matched version, and reports matched/unmatched cases, exact/adjacent agreement, quadratic weighted kappa when defined, and disagreement scenario IDs.
7. Keep private responses outside GitHub unless explicit informed permission to publish has been obtained. Do not label yourself or AI-generated fixtures as external reviewers. Report pre-consensus disagreement before any correction; rule changes require a new version.
No automated real-world enforcement, authority assignment, legal determination or recommendation is attempted by this tool.
