# Frontend implementation runbook

Complete F1 through F5 in order. Run each section's checks before moving on. Start with the fixture preview. The backend has sign-in, workspace, import, analysis review, approval, dashboard, and CSV routes. Use the real routes for F5 once this backend branch is available in your checkout.

Use [DESIGN.md](../DESIGN.md) for tokens, components, and report states. Use the [design brief](design-brief.md) for screen order and the [handoff contract](frontend-backend-contract.md) for paths and data. Use [pages.json](fixtures/pages.json) as the fixture input. Keep fixture payloads out of the production app.

- Create `templates/`, `static/`, and `tools/preview.py`. Leave `app/`, `migrations/`, and the root placeholder files to their existing owners.
- Use Flask and Jinja, plain CSS, and plain JavaScript. The shared Python environment comes from `uv sync --locked`. The preview needs no `.env` or Supabase connection.
- Render the same root templates in preview and production. Use the literal paths in the forms table, Jinja escaping for text, and `|tojson` for chart data. Display the server's aggregate values and status flags. Keep raw survey rows, credentials, clustering, percentages, and suppression decisions out of frontend code.
- When a production route is pending, finish its fixture check and mark that live check pending. Record any contract mismatch with the URL, field, expected value, and observed value. Continue with independent checks.

## F1 · Create the preview and shared layout

1. [x] Run `uv sync --locked` from the repository root. Create these files:

   | File | Responsibility |
   | --- | --- |
   | `tools/preview.py` | Local Flask app, fixture routing, simulated form redirects |
   | `templates/base.html` | Shared HTML shell, page title, navigation, notices, CSS and script blocks |
   | `templates/dashboard.html` | Approved findings |
   | `templates/signin.html` | Researcher sign-in |
   | `templates/workspace.html` | Upload form, saved datasets, recent runs |
   | `templates/import_review.html` | Import counts, issues, confirmation |
   | `templates/analysis_review.html` | Candidate review and approval |
   | `static/css/site.css` | Design tokens, component styles, responsive layout |
   | `static/js/charts.js` | Chart initialization from rendered aggregate JSON |

2. [x] In `tools/preview.py`, resolve paths from `Path(__file__).resolve().parents[1]`. Configure Flask with the root `templates/` and `static/` paths. Load `docs/fixtures/pages.json` once. Bind to `127.0.0.1:5001`. Render the selected fixture as keyword arguments for its template. Return `404` for an unknown fixture. Run it with:

   ```powershell
   uv run --locked python tools/preview.py
   ```

3. [x] Implement the fixture map. A request to `/?fixture=<key>` uses this map. A request to `/` defaults to `dashboard`.

   | Fixture keys | Template |
   | --- | --- |
   | `dashboard`, `dashboard_program`, `dashboard_empty`, `dashboard_inconclusive`, `dashboard_suppressed` | `dashboard.html` |
   | `signin`, `signin_error` | `signin.html` |
   | `workspace`, `workspace_empty`, `workspace_upload_error` | `workspace.html` |
   | `import_review` | `import_review.html` |
   | `analysis_review`, `analysis_running`, `analysis_failed`, `analysis_inconclusive` | `analysis_review.html` |

4. [x] Add the preview routes below. GETs render the mapped fixture. POSTs return `303` to the listed preview URL. Preview POSTs leave fixture files untouched.

   | Preview request | Fixture or redirect |
   | --- | --- |
   | GET `/login` | `signin` |
   | GET `/research` | `workspace` |
   | GET `/imports/<id>` | `import_review` |
   | GET `/runs/<id>` | `analysis_review` |
   | GET `/?program=IT` | `dashboard_program`. An empty program uses `dashboard`. CS and WAD fixture requests can return `404` with “No preview fixture for this program.” Production still shows all supplied options. |
   | POST `/login` | `/research` |
   | POST `/logout` | `/login` |
   | POST `/imports` | `/imports/<id>` using the ID from `import_review` |
   | POST `/imports/<id>/confirm` | `/research` |
   | POST `/datasets/<id>/runs` | `/runs/<id>` using the ID from `analysis_review` |
   | POST `/runs/<id>/approve` | `/?fixture=dashboard` for `selected` or `/?fixture=dashboard_inconclusive` for `inconclusive` |

   The run fixture supplies candidate details for its existing `analysis.preview_k` only. For a different requested `k`, show the candidate table and a note that the preview has no profile for that count. Check the real candidate previews and CSV downloads in F5.

5. [x] Add the design tokens to CSS custom properties in `static/css/site.css`. Use the exact colors and type scale in [DESIGN.md](../DESIGN.md). Create the shared page frame, notices, form controls, panels, and table styles. In `base.html`, link the study name to `/`. Show **Researcher workspace** linking to `/research` when `page.signed_in` is true and **Researcher sign-in** linking to `/login` otherwise. Show **Mock data** in test mode. Use a text identity.
6. [x] Check `/?fixture=dashboard` and `/?fixture=workspace` without starting the backend. Both pages render through `base.html`, load CSS, and display the fixture banner.

## F2 · Build the dashboard

1. [x] In `dashboard.html`, render this order. Title and mock label, then dataset reference and approval date, then program filter and export, then valid-response count, study hours, group distribution, habit distributions, and overall evaluation metrics.
2. [x] Make the filter a GET form to `/`. Use a `program` select populated from `filters.options`, select `filters.program`, and add an **Apply** button. Display **Mean study hours/day** and **Median study hours/day** from `report.summary`. Display the denominator from `report.scope.valid_n`. Use `report.export_url` as the link when present.
3. [x] Build a labeled bar chart for selected-group percentages and a matching table with group name, count, and percentage. Assign a stable color per group ID within the report and use the documented chart palette. Store the Chart.js 4.5.1 UMD bundle and its license in `static/vendor/` as `chart.umd.min.js` and `chart.js.LICENSE.md`. Load the local bundle before `charts.js` on chart pages. Use a JSON script element for chart inputs. Keep tables and labels visible if scripts fail. Use text for suppressed values and an em dash for unavailable metrics. Keep genuine zeros visible and exclude suppressed values from plotted points and tooltips. [Chart.js 4.5.1 package](https://www.jsdelivr.com/package/npm/chart.js?version=4.5.1)
4. [x] Open and check each dashboard fixture:

   | Fixture | Pass condition |
   | --- | --- |
   | `dashboard` | 72 valid responses and selected groups. |
   | `dashboard_program` | IT selected, 24 valid responses, scoped export link. |
   | `dashboard_empty` | **No approved report yet.** Hide numeric cards, charts, and export. |
   | `dashboard_inconclusive` | Descriptive findings and the server's inconclusive explanation are visible. Group bars are hidden. |
   | `dashboard_suppressed` | The privacy message is visible. Protected values are absent from chart data and numeric placeholders. |

5. [x] Check the dashboard at 390 px and 1440 px. Use a single column on phones, wrap report controls, and keep wide tables inside labeled scroll regions. Verify visible keyboard focus and readable chart units.

## F3 · Build sign-in, workspace, and import review

1. [x] In `signin.html`, render visible email and password labels, an inline error from `form.error`, and the sign-in form in the table below. Use `form.email` as the email value, leave the password blank, and set autocomplete to `username` and `current-password`.
2. [x] In `workspace.html`, show the upload form first, then saved datasets and recent runs. Show **No saved datasets yet** and **No analysis runs yet** when applicable. Show file errors from `form_error` next to the upload and reuse `upload_version` when supplied. State “CSV up to 1 MiB and 5,000 responses.” Show **Run analysis** for each dataset ID and link known run IDs to `/runs/<id>`. Include the sign-out form and a link back to `/`.
3. [x] In `import_review.html`, show file name, questionnaire version, submitted, accepted and excluded counts, and then the issue table. Table columns are **Row**, **Field**, **Severity**, and **Reason**. Use the supplied values and text status labels. Show the confirmation form only when `import_review.can_confirm` is true, and show a return link to `/research` in every state. When exclusions exist, both the checkbox and note are required. Restore optional `confirmation.acknowledged` and `confirmation.note` after an error. If no rows are accepted, show “Upload a corrected CSV with at least one eligible response.”
4. [x] Use the exact form names and actions below. All forms in the table are POST and include hidden `csrf_token` from `page.csrf_token`.

   | Form | Action | Other fields |
   | --- | --- | --- |
   | Sign in | `/login` | `email`, `password` |
   | Sign out | `/logout` | None |
   | Upload CSV | `/imports` | `file`, `questionnaire_version`. Set `enctype="multipart/form-data"`. |
   | Save dataset | `/imports/<import_id>/confirm` | When exclusions exist, checkbox `confirm_exclusions` with value `on` and textarea `exclusion_note`. |
   | Run or retry analysis | `/datasets/<dataset_id>/runs` | None |
   | Approve report | `/runs/<run_id>/approve` | `decision` of `selected` or `inconclusive`, `selected_k` for `selected`, and required `rationale`. |

5. [x] Check `signin`, `signin_error`, `workspace`, `workspace_empty`, and `workspace_upload_error`. In `import_review`, verify six submitted, four accepted, two excluded, issues on rows 3 and 5, and both exclusion fields. Take the mock form path from sign-in through dataset confirmation using the keyboard.

## F4 · Build analysis review and approval

1. [x] In `analysis_review.html`, show the run and dataset IDs and **Draft**. Use `analysis.status` to choose the next visible action:

   | Status | Display |
   | --- | --- |
   | `running` | Progress notice and **Refresh status** link to the run. Hide approval. |
   | `failed` | `analysis.error` and the **Retry analysis** form for the same dataset. Hide approval. |
   | `complete` | Descriptive findings, candidate table, supplied profile and sensitivity rows, then the approval form. |

2. [x] Read the descriptive preview from `analysis.report_preview` when present. In the candidate table, show **Groups**, **Inertia**, **Silhouette**, **Davies–Bouldin**, **Mean stability (ARI)**, and **Group sizes**. Each eligible row links to `/runs/<run_id>?k=<k>`. Show the backend reason next to unavailable or ineligible values. For the current selection, list each sensitivity configuration, its ARI, group sizes, and note.
3. [x] In the approval form, label the choices **Use selected groups** and **Report inconclusive clustering**. Allow selected groups only when `analysis.preview_k` matches an eligible candidate. For a selected result send that eligible `k` in `selected_k`. For an inconclusive result omit or disable that field. Start with the decision unselected if both options are available. Require a rationale and show that approval replaces the current dashboard. Preserve values and show the server message when an approval is rejected.
4. [x] Check `analysis_review`, `analysis_running`, `analysis_failed`, and `analysis_inconclusive`. The first fixture must show candidate and sensitivity values. The inconclusive fixture must show descriptive findings and offer only the inconclusive decision. The running and failed fixtures must show no approval action.

## F5 · Verify with the real backend

1. [x] Run the fixture preview and verify all 15 keys in F1. Check tab order, labels, focus styles, reduced motion, and chart tables at 390 px and 1440 px. With chart JavaScript blocked, verify the dashboard table still reads correctly.
2. [ ] Use the backend developer's test environment to start `uv run --locked flask --app app run`. Check sign-in, workspace, upload, import review, and save with the existing test researcher and the [mock CSVs](fixtures/README.md). Verify the valid CSV saves 72 rows, the invalid CSV needs an acknowledgment and note, and the missing-column CSV shows an inline error. Use the fixture preview for any backend paths still pending.
3. [ ] When B4 and B5 land, repeat the full flow in the real app. Sign in, upload, review, save, run, preview a candidate, approve, open the dashboard, filter by program, and export. Follow the supplied export URL to `/report.csv` and compare the chart, table, and CSV values for the same filter. Confirm that the previous report remains visible until replacement approval and run the rest of the [joint release checks](../TODO.md#joint-release-checks).
4. [ ] Record which tests used fixtures and which used real routes. Include browser, widths, fixture keys, mock dataset, and any pending paths. Complete usability sessions with mock data before cutover. After cutover, use the local preview for mock work and rehearse the approved study report while signed in. Keep actual responses and private screenshots out of the repository.

## Implementation record · 2026-12-09

- **Environment.** `uv sync --locked` completed and created `.venv` with CPython 3.14.2. The fixture preview runs with `uv run --locked python tools/preview.py` on `127.0.0.1:5001`.
- **Fixture coverage.** All 15 F1 keys rendered with HTTP 200. `/?program=IT` selected the IT fixture; `/?program=CS` and `/?program=WAD` returned 404 with **No preview fixture for this program.** Unknown fixture keys returned 404. POSTs returned 303 to the documented preview URLs.
- **Browser checks.** Headless Chrome was used at 390 × 900 and 1440 × 900. No fixture produced page-level horizontal overflow. Wide tables scrolled inside their labelled regions. Focus outlines were visible in tab order, including the table scroll regions. Reduced-motion emulation removed transitions and animations. With JavaScript disabled, the dashboard group table still listed all groups, counts and percentages. `static/js/forms.js` marks submitted forms busy and prevents duplicate submission.
- **Mock workflow.** The keyboard path sign in → upload → import review → acknowledge exclusions and note → save dataset completed in the fixture preview. Uploading `docs/fixtures/survey-valid.csv` only simulated the flow; preview POSTs did not write fixture files.
- **Charts.** Chart.js 4.5.1 UMD and its MIT licence are stored in `static/vendor/`. The dashboard JSON excluded suppressed values from plotted points and tooltips while keeping genuine zero values in the table.
- **Pending live checks.** Production dashboard (`/`), CSV export (`/report.csv`), run review (`/runs/<id>`) and approval (`/runs/<id>/approve`) routes are not registered in `app/` yet. F5.2 and F5.3 need the backend test environment, a reachable Supabase test project and the test researcher. No fixture contract mismatches were observed.
- **Local test-run note.** `uv run --locked python -m unittest discover -s tests` currently stops before test discovery because the local Application Control policy blocks the psycopg binary DLL. This is an environment issue outside the frontend files.

## Integration record · 2026-12-10

- **Fixture preview.** All 15 fixture keys rendered using the shared templates.
- **Production routes.** Headless Chromium at 1440 × 900 exercised sign-in, CSV validation, dataset confirmation, K-Means review, approval, filtering, export, and logout. The valid fixture saved 72 responses, with 24 in IT. The exclusions fixture saved four after acknowledgment and a note. Chromium also checked overflow at 390 px.
- **Report replacement.** The previous report stayed visible until approval. The inconclusive replacement kept the descriptive results, and the previous CSV URL returned 409 with a link to the current dashboard.
- **Verification scope.** The browser used a local Flask server with synthetic data and test doubles for Supabase authentication and PostgreSQL. The local Python environment passed all 73 tests. Hosted Supabase and Render checks remain pending.
