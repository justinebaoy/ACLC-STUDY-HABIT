# Development checklist

**Defense:** December 15, 2026. Start both tracks in parallel. The frontend uses the approved [design system](DESIGN.md) and synthetic page fixtures. The backend starts with the [development spec](docs/development-spec.md) and mock CSV validation. Both use the same [handoff contract](docs/frontend-backend-contract.md) and [mock fixtures](docs/fixtures/README.md).

| Owner | Build from | First deliverable |
| --- | --- | --- |
| Frontend | [Frontend checklist](docs/frontend-todo.md) | Local fixture preview and the approved findings dashboard. |
| Backend / ML | [Backend and ML checklist](docs/backend-ml-todo.md) | Local Flask app, test database schema and authenticated researcher workspace. |

## Shared kickoff · Dec. 8

- [ ] **Both** — Read the acceptance checks below. Agree on the form names, template contexts and file ownership in the handoff contract. Record any change there and update its fixtures together.
- [ ] **Both** — Name one owner for the Google Forms export, consent and eligibility checks, and the Dec. 13 handoff. Start approved survey collection in parallel with development. Use the [standard CSV header](docs/survey-import-template.csv).
- [ ] **Frontend** — Start with the fixture preview and approved findings dashboard. **Backend** — Connect the single Supabase project in test mode and start app setup and access checks. Make changes in the directories owned by each track.

## Shared milestones

- [ ] **Dec. 11** — Merge the first complete mock-data flow. Sign in, upload, review, save, analyze, approve, view and export. Replace temporary route tests and fixture-only previews with an integration run on the actual application.
- [ ] **Dec. 12–13** — Run the 15-user task-based usability evaluation with mock data and retain the evidence. Target Dec. 13 for the collected-data handoff, subject to approval and recruitment progress. Then follow the [cutover checklist](docs/backend-ml-todo.md#b6--integrate-deploy-and-prepare-the-defense-dataset) before importing collected responses.
- [ ] **Dec. 14** — Verify the approved study report and rehearse on the defense display. Record the exact report version and export the approved aggregate backup.

## Joint release checks

- [ ] With mock data, complete sign-in → upload → review → confirm → run → approve → view → export in a browser.
- [ ] Verify invalid CSV behavior and an inconclusive result. Confirm an inconclusive approved report still shows descriptive statistics.
- [ ] Stage and analyze a replacement. Verify the previous approved report stays visible until the new snapshot is approved. Verify rejected approval or a failed run leaves the current report intact.
- [ ] Filter by program. Check its denominator and membership against the approved overall assignment. Check that protected counts and percentages cannot be reconstructed through the dashboard or the export.
- [ ] Verify public viewing and exports during mock testing. After cutover, verify the empty report state, researcher-only access to the dashboard and export, and rejection of any stale test instance before the collected import.
- [ ] Record the exact commit, deployment, dataset version, approved report ID, and mock usability evidence used for the rehearsal. Present the collected results from the restricted app on Dec. 15.
