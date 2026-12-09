# Development specification

The approved research proposal governs survey wording and analysis. This specification defines the prototype that the two developers will build for the December 15 defense. Start from [TODO.md](../TODO.md), use the [handoff contract](frontend-backend-contract.md), and follow the [single-project decision](adr/0003-one-supabase-project.md) and [cutover checklist](backend-ml-todo.md#b6--integrate-deploy-and-prepare-the-defense-dataset).

## Defense workflow

1. A researcher signs in and uploads the standardized CSV. The importer shows validation errors by row. The researcher submits a corrected file or confirms eligible exclusions and records their reasons.
2. Confirming an import saves a dataset version. The researcher starts an analysis for that version and reviews the descriptive results, candidate group counts, stability and sensitivity checks. The researcher records the reason for the selected result or marks clustering as inconclusive.
3. Approval saves an aggregate report. The dashboard presents that report, including when clustering is inconclusive. Program filters use the overall group assignments. The export reflects the same approved data and disclosure rules as the dashboard.
4. The public dashboard displays labeled mock results during testing. After the cutover, authorized researchers sign in to the same app to present approved results from the collected responses. The CSV format is the same in both phases.

Survey collection takes place in Google Forms or another approved channel. Students have no application accounts. Registration, survey authoring, and editing published reports are outside the defense workflow. Use one Flask app with Jinja, CSS, JavaScript and Chart.js, with pandas and scikit-learn for analysis. Use Supabase Auth and PostgreSQL, and deploy the Flask app on Render with Gunicorn.

## Ownership and repository layout

| Owner | Files and decisions |
| --- | --- |
| Backend/ML | `app/` for Flask views, authorization, CSV validation, analysis, persistence, aggregate reporting and exports. `migrations/` for the database schema. Configuration, dependencies and production startup. |
| Frontend | `templates/` and `static/` for presentation, browser behavior and charts. `tools/preview.py` for rendering those templates locally from the shared fixtures. The preview has no production entry point. |
| Both | This spec, the handoff contract, synthetic fixtures and the integration checks. Agree on changes to fields, form names or routes before changing either implementation. |

Flask will render the templates and handle form submissions. The backend owns the data and access decisions. The frontend owns how users interact with and understand them. Each branch can start from the same fixtures and contract. Use short, separate branches and integrate each completed stage into the shared app.

## Data and state

- Accept the [16-column template](survey-import-template.csv). Use Appendix A of the proposal for category labels, the stated numeric formats, and the question order. The researcher confirms consent and eligibility before transfer from the survey source. Record the questionnaire version at import. Preserve original response values in the stored dataset.
- Missing, duplicate or unexpected column names are file errors. Invalid values are row errors. Keep identical answer patterns unless a researcher has separate evidence of duplication. Use the adviser-approved high-hours threshold when available to flag in-range values for review. If the threshold is pending, record it as pending and test hard range validation independently.
- An import preview is an authenticated, server-side draft. Confirming it records accepted response rows and exclusions in one transaction. Drafts and accepted datasets belong to the active data phase. Repeating the same confirmation returns the existing saved version. An import with zero accepted rows cannot be saved.
- A dataset version remains fixed once saved. Each analysis run records that version, settings, library versions, candidate metrics and its result. A failed analysis can be retried as a new run. Initial implementation can run analysis in the request after timing it with the proposed sample size on the selected host. Keep the server-rendered pages independent of the execution mechanism.
- Descriptive summaries remain available for inconclusive clustering. Review the agreed scaling, grouping settings, seed and sensitivity procedure in Phases 3 and 4 of the proposal. Produce one overall grouping and derive program comparisons from it.
- Approval creates an immutable aggregate snapshot and switches the current dashboard to it in the same transaction. The previous report stays current if the write fails. Reloading the same approval must not create another snapshot. See [ADR 0002](adr/0002-publish-approved-report-snapshots.md).

### Minimum database schema

| Table | Required data and constraints |
| --- | --- |
| `researchers` | Auth user UUID as primary key and an `active` flag. Only active, explicitly provisioned accounts can use researcher routes. |
| `import_previews` | ID, researcher ID, source filename, questionnaire version, validation summary, accepted rows, issues and creation time. Store only normalized survey columns and issue descriptions. Keep previews private and remove them under the project's approved retention rules. |
| `datasets` | ID, unique source preview ID, questionnaire version, confirmation time, accepted count and confirmed exclusions with the researcher's note. The unique preview ID prevents duplicate confirmations. |
| `survey_responses` | Dataset ID, original CSV row number and response values. Use `(dataset_id, source_row)` as the unique key so identical sets of answers remain distinct. |
| `analysis_runs` | ID, dataset ID, creator, timestamps, status, settings, library versions, descriptive summaries, candidate metrics, candidate assignments and sensitivity results. Assignments stay private. Record an error summary for failed runs. |
| `reports` | ID, unique analysis run ID, outcome and selected `k` if applicable, approval rationale, approver, time and sanitized aggregate payload. Saved snapshots are immutable. |
| `published_report` | Singleton with a nullable reference to the current report and a required data phase (`test` or `research`). Initialize to `test` with a null report. Update the pointer and insert the approved report in a single transaction. |

Use server environment settings `APP_ENVIRONMENT` (`test` or `research`), `SECRET_KEY`, `DATABASE_URL`, `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY`. The single project starts in `test` and moves to `research` during cutover. Before any request that reads or writes project data, check that `APP_ENVIRONMENT` matches the database phase. Return a generic 503 when the phase cannot be checked or the modes disagree. Keep hosted project secrets out of the fixture preview.

## Access and disclosure

- In test mode, visitors can read and export the current mock report. Researcher actions require sign-in. In research mode, viewing or exporting the dashboard also requires authorized researcher membership.
- Check authorized researcher membership on the server and use CSRF protection for state-changing forms. Store credentials in the server environment. Keep actual CSVs, secrets and row-level logs out of Git, frontend contexts for reports, and public error messages.
- The server applies the school's small-count policy and complementary suppression before serialization. The approved proposal's working threshold is fewer than five. If a filtered breakdown cannot be safely disclosed, return a suppressed value without its raw count or percentage. Check totals and available filters together for subtraction or comparison leaks. Apply the same rules to charts, tables and exports.

## Definition of ready for defense

- A researcher can sign in, upload and validate a CSV, save its accepted version, run and review analysis, and approve a report. A panelist can follow the presentation of the approved aggregate results.
- A prior approved report remains visible after a new import, failed run, or saved draft. Program filters preserve membership, exports match the public-facing values for their scope, and unauthorized viewers cannot retrieve actual reports or raw data.
- The team has integration test evidence from both phases, 15 users have completed the planned usability tasks with mock data before answering SUS, and the report for the collected dataset has been reviewed. If approval or collection delays prevent analysis, the defense clearly identifies that limitation and labels mock content as a system walkthrough.
