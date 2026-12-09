# Frontend and backend handoff

Both developers use the [synthetic page fixtures](fixtures/pages.json). The fixture keys `signin`, `workspace`, `import_review`, `analysis_review`, `dashboard`, `dashboard_empty`, `dashboard_inconclusive` and `dashboard_suppressed` map to the contexts below. Keep the production rendering and the fixture preview on the same templates.

## Routes and ownership

All routes are GET unless marked POST. Paths are lower case. IDs are opaque strings. Read-only GET results use the authenticated user's existing session when one is required. On successful POST, redirect with status 303 to the relevant page. On validation errors, render the relevant template with the submitted values and an explanation. The backend binds all mutations to the authorized researcher and the matching object in the current environment.

| Route | Template or action | Scope and form fields |
| --- | --- | --- |
| `/` | `templates/dashboard.html` | Latest approved report. Optional `program=IT`, `CS` or `WAD`; an absent program parameter means all programs. |
| `/report.csv` | Download an aggregate CSV | Same report and optional program filter as the dashboard. Require `report_id` from its export link. If approval changed since the page was loaded, return 409 with a link to the current dashboard. |
| `/login` and `POST /login` | `templates/signin.html` | Named researcher account. POST fields `email`, `password` and `csrf_token`. Redirect to `/research` on success. |
| `POST /logout` | End session | `csrf_token`. Redirect to the sign-in page. |
| `/research` | `templates/workspace.html` | Authorized researchers. Recent saved datasets and runs, upload form and links to the current report. |
| `POST /imports` | Stage and validate | Multipart fields `file`, `questionnaire_version` and `csrf_token`. Redirect to `/imports/<import_id>`. File-level errors return to the workspace. |
| `/imports/<import_id>` | `templates/import_review.html` | Preview counts and row issues. |
| `POST /imports/<import_id>/confirm` | Save a dataset version | `csrf_token`, optional `confirm_exclusions` and `exclusion_note`. If the preview has exclusions, both exclusion fields are required. Correcting input starts a new preview through `POST /imports`. |
| `POST /datasets/<dataset_id>/runs` | Start analysis | `csrf_token`. Redirect to `/runs/<run_id>`. A failed run has a retry action that submits a new run against the same dataset. |
| `/runs/<run_id>` | `templates/analysis_review.html` | Optional `k` previews an eligible candidate. Shows descriptive results, metrics and usable candidate profiles before approval. |
| `POST /runs/<run_id>/approve` | Publish the reviewed snapshot | `csrf_token`, `decision` (`selected` or `inconclusive`), optional `selected_k`, and required `rationale` of up to 2,000 characters. A selected outcome requires an eligible `selected_k`. Redirect to the run review after approval. |

Return 404 for unknown IDs. Require researcher sign-in on researcher pages and, in research mode, on the dashboard and exports. An authenticated account without access receives 403. If the configured mode and database phase disagree or the phase cannot be checked, return a generic 503 before serving or accepting project data. On preview or draft validation errors, return 422. A pending or failed run never replaces the approved report. The frontend may use an ordinary page reload to refresh a running analysis.

## Template data

All pages receive a `page` object with `environment` (`test` or `research`), `signed_in`, `csrf_token` for forms, and `notices`, a list of `{kind, text}` messages. Test results visibly say **Mock data**. Render backend-provided values with ordinary escaping. Charts receive aggregate data only. Format values in display units, and place a data table beside or below each chart so the values are also readable without charts.

| Page | Backend context |
| --- | --- |
| Sign-in | `form` with `email` and `error`. Never repopulate the password. |
| Workspace | `datasets` list with `{id, label, valid_rows, questionnaire_version}`. `runs` list with `{id, dataset_id, status, label}`. `form_error` for upload failures. Optional `upload_version` preserves the entered questionnaire version after a file error. |
| Import review | `import_review` with `id`, `filename`, `questionnaire_version`, `total_rows`, `accepted_rows`, `excluded_rows`, `can_confirm`, and `issues`. Each issue has `{row, field, severity, message}`. Row 1 is the header, so the first response is row 2. `severity` is `error` for an excluded row and `warning` for an accepted row flagged for manual review. Multiple issues on one row count as one exclusion. Optional `confirmation` has `{acknowledged, note}` to preserve form values after a confirmation error. |
| Analysis review | `analysis` with `id`, `dataset_id`, `status` (`running`, `complete` or `failed`), `error`, `preview_k`, `candidates`, `sensitivity`, and `report_preview`. Candidate fields are `{k, eligible, inertia, silhouette, davies_bouldin, stability_ari, sizes, reason}`. The main comparison uses the mean of the available primary-versus-alternate seed ARIs and keeps the individual comparisons in storage. Sensitivity rows have `{configuration, ari, sizes, note}` and optional aggregate `profile_changes`. When clustering is inconclusive or comparisons are unavailable, metric values can be `null` and reasons are shown in text. Optional `analysis.approved_report_id` identifies a prior approval and hides the approval form. Optional `approval` has `{decision, rationale}` to preserve form values after an error. |
| Dashboard | `report`, which can be `null`, and `filters` with `program` and `options`. The server has already applied the selected filter to the report's `scope`, `summary`, and `groups`. Candidate metrics describe the overall analysis. |

### Report object

- `id`, `dataset_id`, `analysis_id`, `questionnaire_version`, `approved_at` and `overall_valid_n` identify the snapshot. A draft preview uses `null` for `id` and `approved_at`. The released report uses `null` for `overall_valid_n` if the overall count is suppressed.
- `scope` has `{program, valid_n, suppressed}`. `program` is `null` for the overall report. For a suppressed scope, use `valid_n: null` and no scoped values.
- `summary` has `study_hours_mean`, `study_hours_median`, and `distributions`. Each distribution has `{label, categories}`. Each category is `{label, count, percent, suppressed}`. Both numbers are `null` for a suppressed category. Numeric percentages go from 0 to 100.
- `groups` has `{status, selected_k, note, rows}` with optional `suppressed` on the released report. Status is `selected` or `inconclusive`. Each row has `{id, label, count, percent, suppressed}`. Percent is the share of valid responses in the selected scope. Inconclusive and suppressed group breakdowns have no group rows. Show the explanation from `note`.
- `metrics` is the overall list of candidate metrics summarized in the analysis context. It contains no row-level assignments. A released candidate has `sizes: null` and `sizes_suppressed: true` when the size array is withheld. If `sizes` is `null` for another reason, show the unavailable state. `export_url` is a server-supplied URL or `null` when export is unavailable.
- A selected draft can include `group_profiles` with `{id, label, summary}` entries. Each summary holds original-unit study hours and distributions for that group. This field is for researcher review.

An export can include multiple report sections in one CSV. Use columns `section,metric,category,program,count,percent,value,status`, no identifiers for survey respondents, and empty numeric cells with `status=suppressed` when applicable. Use the values displayed for the chosen snapshot and scope, including its approved rounding and disclosure decisions.

The dashboard and CSV use the same release projection. It rounds percentages to one decimal place, study hours to two, and evaluation metrics to three. If any program has one to four responses, program counts and scoped results are withheld together. If a distribution or group breakdown has a protected cell anywhere among the scopes, the matching breakdown is withheld across scopes so subtraction cannot recover the cell. Group labels and candidate size arrays are withheld when they would expose protected group figures.

## Working independently

The frontend preview reads `docs/fixtures/pages.json` and renders the matching page with fake IDs and form submissions that return to fixture pages. It does not depend on Supabase, an upload pipeline or a running analysis. The backend can test the real routes with temporary templates or route tests until the frontend branch merges. After merging, run the same browser scenarios against real routes using the shared mock CSVs. Both developers update this contract and its fixtures together when a field changes.
