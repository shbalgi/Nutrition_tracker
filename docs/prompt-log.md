# Prompt Log

This log lists the prompts used, the key outputs, the follow-ups, and the decisions made.

| Step | Prompt (summary) | Key output | Decision / outcome |
|---|---|---|---|
| Constitution | `/speckit-constitution`: clean structure, validation, essential testing, basic security | Constitution v1.0.0 with principles I to IV | None |
| Specify | `/speckit-specify`: targets, dishes, logging, gauges, history, rules | `spec.md` with 5 stories, FR-001 to FR-028, SC-001 to SC-008 | Checklist passed |
| Clarify | `/speckit-clarify` | 6 answers recorded (see `clarification-log.md`) | Imperial units, email/password sign-in, ±500 kcal, archive dishes, permanent deletion |
| Plan | `/speckit-plan` with JS-first stack | Conflict flagged | Python with Flask selected (D1). Plan, research, data model, API contract, quickstart written. |
| Tasks | `/speckit-tasks` | 62 tasks in 8 phases | None |
| Analyze | `/speckit-analyze` | No CRITICAL; I1 and I2 (HIGH) | Both remediated |
| Implement | `/speckit-implement` | Full application and tests; checklist gate passed | Defaults D2 to D7 confirmed before continuing |
| Follow-up | Where to register for the first time | "Create an account" link added on sign-in page | Fixed |
| Follow-up | Add Indian dishes to the starter list | 13 dishes added (33 total) | Values are estimates (U3) |
| Follow-up | Monthly, quarterly, yearly graphs instead of tables | Shaded line charts, target and actual combined per nutrient | Five graphs. Stale-server issue resolved by restart. |
| Follow-up | How to start the server again | `$env:SECRET_KEY` and `FLASK_APP` set, then `python -m flask run --port 5055` | None |
| Documentation | Prompts for the submission document (Word and Markdown) | Single document with the 10 required topics | Screenshots and README added |
| Repository | Git repository with SDD artifacts, `docs/`, and `screenshots/` | Artifacts committed in the project; secrets check run | Word document kept outside the repository |
