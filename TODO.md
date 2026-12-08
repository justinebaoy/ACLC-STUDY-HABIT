# Development checklist

**Defense:** December 15, 2026. Both tracks can start from the same [spec](docs/development-spec.md), [handoff contract](docs/frontend-backend-contract.md) and [mock fixtures](docs/fixtures/README.md). The backend track can start immediately. Use the Impeccable design review to approve `DESIGN.md` before writing frontend templates, styles or preview code.

## Shared kickoff · Dec. 8

- [ ] **Both** — Read the acceptance checks below. Agree on the form names, template contexts and file ownership in the handoff contract. Record any change there and update its fixtures together.
- [ ] **Both** — Name one owner for the Google Forms export, consent and eligibility checks, and the Dec. 13 handoff. Start approved survey collection in parallel with development. Use the [standard CSV header](docs/survey-import-template.csv).
- [ ] **Frontend + researcher** — Finish the Impeccable design review and confirm `DESIGN.md` before starting the frontend. Prioritize the page and states needed for the defense.

## Backend / ML track

- [ ] **Dec. 8–9** — Create the Flask entry point, environment configuration, Supabase connection and schema migrations. Use separate test and research settings. Verify a permitted researcher can sign in and an unapproved account cannot mutate data. Keep a setup command and required configuration names in the project README.
- [ ] **Dec. 9** — Implement CSV upload, column and value checks, and server-side import preview. Run `survey-valid.csv`, `survey-invalid-rows.csv` and `survey-missing-column.csv` through validation. Verify exclusions, row numbers and required-column errors.
- [ ] **Dec. 9–10** — Implement import confirmation and immutable dataset versions. Verify repeat submission returns the same version, preserves original values and retains exclusion reasons.
- [ ] **Dec. 10–11** — Generate descriptive statistics and run the approved K-Means, seed stability and sensitivity procedures. Save reproducibility metadata. Verify the valid mock file produces candidate scores and `survey-inconclusive.csv` produces descriptive results with an inconclusive analysis. Compare repeated runs with the same settings.
- [ ] **Dec. 11** — Implement researcher review, snapshot approval, the approved dashboard context and filtered CSV export. Verify privacy suppression server-side and confirm that a replacement only appears on approval. Hand the frontend developer the running routes and a test researcher account through an approved private channel.
- [ ] **Dec. 12–13** — Deploy the same commit to both Render services, using separate Supabase projects. Verify permissions, deployment isolation and the aggregate report paths. Import the approved study CSV into the research deployment once it is ready.
- [ ] **Dec. 14** — Review the selected group count or inconclusive outcome, document the rationale and approve the actual defense report. Verify the export and save the approved aggregate copy for the rehearsal.

## Frontend track

- [ ] **After design approval** — Implement the approved visual tokens and shared Jinja layout. Add a local fixture preview using `tools/preview.py` and the agreed template paths. Verify the templates can render without backend services.
- [ ] **Dec. 9–10** — Build sign-in, the researcher workspace, and import review with counts, readable row errors, a re-upload action and explicit exclusion confirmation. Check the empty workspace, invalid upload, and flags on the fixture preview.
- [ ] **Dec. 10–11** — Build analysis review and the dashboard. Render pending, failed, complete, inconclusive, empty and suppressed states. Wire program filtering, approval and export per the contract. Check keyboard use, mobile layout, and chart labels and their accompanying tables.
- [ ] **Dec. 11** — Integrate the templates with actual Flask routes. Repeat the fixture scenarios against the mock-data deployment. Log discrepancies in the contract and resolve them with the backend developer.
- [ ] **Dec. 12–13** — Conduct the 15-user mock-data usability evaluation. Use role-appropriate tasks before the SUS questionnaire. Record which tasks users finished, where they were blocked, and the SUS results. Fix blockers and verify the affected tasks again.
- [ ] **Dec. 14** — Rehearse on the presentation device. Check readable text and charts, the selected program and denominator, and the aggregate report download containing the approved study results.

## Joint release checks

- [ ] With mock data, complete sign-in → upload → review → confirm → run → approve → view → export in a browser.
- [ ] Verify invalid CSV behavior and an inconclusive result. Confirm an inconclusive approved report still shows descriptive statistics.
- [ ] Stage and analyze a replacement. Verify the previous approved report stays visible until the new snapshot is approved. Verify rejected approval or a failed run leaves the current report intact.
- [ ] Filter by program. Check its denominator and membership against the approved overall assignment. Check that protected counts and percentages cannot be reconstructed through the dashboard or the export.
- [ ] Verify visitors can read only the mock report in the test deployment. Verify unauthenticated requests cannot read or export the actual report and that the researcher actions are restricted in both deployments.
- [ ] Record the exact commit, deployment, dataset version, approved report ID, and usability evidence used for the rehearsal. Present the collected results from the research deployment on Dec. 15.
