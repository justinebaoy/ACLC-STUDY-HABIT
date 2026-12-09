# Mock survey and page data

All records here are synthetic. Use them in the local fixture preview and in the hosted app during mock testing. After cutover, keep using the local preview for synthetic data and use the restricted hosted app for the collected study CSV.

| Fixture | What to verify |
| --- | --- |
| `survey-valid.csv` | 72 valid rows across IT, CS and WAD. Use this to exercise validation, descriptive summaries, and candidate cluster counts. |
| `survey-invalid-rows.csv` | Six submitted rows. CSV row 3 exceeds the study-hour range and row 5 has an unknown program. Four rows remain eligible, including two identical response patterns. |
| `survey-missing-column.csv` | The required `study_hours` column is absent. Validation reports a file error before saving a dataset. |
| `survey-inconclusive.csv` | 12 complete responses have one distinct study-habit pattern. Descriptive results remain available while clustering is inconclusive. |
| `pages.json` | Complete Jinja contexts for sign-in, workspace, import review, analysis review and dashboard. Each named variant is suitable for preview without Supabase. |

Use `dashboard` for the first viewport review, `dashboard_program` for filtered percentages and export, and `dashboard_empty`, `dashboard_inconclusive` and `dashboard_suppressed` for edge states. For researcher pages, try the upload-error, analysis-running and analysis-failed variants as well as the successful paths.

The dashboard example's sample size and study-hours summaries correspond to the valid CSV. Group assignments and candidate scores in the page fixtures are illustrative UI values. Check actual clustering outputs by running the backend with fixed settings and reviewing the resulting groups and scores.
