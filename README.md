# ACLC Study Habits Analysis System

[Open the live website](https://aclc-study-habit.onrender.com/)

This project analyzes reported study habits among Information Technology, Computer Science, and Web Application Development students at ACLC College of Tacloban. Researchers import survey responses from a CSV file, review invalid rows, and save a dataset. The app summarizes the responses and uses K-means to compare possible groupings. Researchers approve a report with either a selected grouping or an inconclusive result. The dashboard displays the approved findings, filters them by program, and exports an aggregate CSV.

The app uses Flask for the website, scikit-learn for clustering, and Supabase for researcher sign-in and PostgreSQL storage.

## Demo

The presenter guide explains the study, the analysis, and the published results. It includes a script, screenshots, and answers to panel questions. [Markdown guide](docs/demo-guide.md) · [PDF guide](docs/demo-guide.pdf)

To rehearse with synthetic data, start the local preview. It uses saved examples and runs without a Supabase connection. Use the [survey CSV template](docs/survey-import-template.csv) for actual imports and the [synthetic fixtures](docs/fixtures/README.md) for test data.

```powershell
uv sync --locked
uv run --locked python -m tools.preview
```

Open the [local preview](http://127.0.0.1:5001/).

## Local setup

Use Python 3.14 and uv. Run the commands from the repository root. Copy the example environment file if you do not already have a local `.env`.

```powershell
uv sync --locked
Copy-Item .env.example .env
```

Fill in `.env` with settings from one Supabase project. Use synthetic data in `test` mode.

| Setting | Value for local testing |
| --- | --- |
| `APP_ENVIRONMENT` | `test` |
| `SECRET_KEY` | A random session secret. Generate one with `uv run --locked python -c "import secrets; print(secrets.token_hex(32))"`. |
| `DATABASE_URL` | The project's PostgreSQL connection string. |
| `SUPABASE_URL` | The project's API URL. |
| `SUPABASE_PUBLISHABLE_KEY` | The project's publishable key. |

For a new database, apply the initial migration once with `APP_ENVIRONMENT=test`. For an existing installation, run the command without `--apply` to check schema access, the database phase, and whether the database has a current report. Keep the `study_habits` schema outside the schemas that the Supabase Data API exposes.

```powershell
uv run --locked python -m app.database_setup --apply
```

Start Flask, then open [the local app](http://127.0.0.1:5000/). In a second terminal, use the health endpoint to check that Flask is running.

```powershell
uv run --locked flask --app app run
# Run this in a second terminal.
Invoke-RestMethod http://127.0.0.1:5000/health
```

## Tests

Run the automated tests without a Supabase connection.

```powershell
uv run --locked python -m unittest discover -s tests -v
```

## Render deployment

The Blueprint defines a free Python web service. Render installs the locked dependencies, starts Gunicorn, and checks `/health`. The Blueprint sets `autoDeployTrigger: checksPass`. [Project Blueprint](render.yaml) · [Render Blueprint reference](https://render.com/docs/blueprint-spec)

1. Connect the GitHub repository as a Blueprint in Render. Select the branch you want to deploy.
2. For a test deployment, set `APP_ENVIRONMENT=test`. Use the Supabase Session pooler connection string for `DATABASE_URL` and the same project's API URL and publishable key. The Blueprint generates `SECRET_KEY`.
3. After deployment, check `/health`. Sign in and review a synthetic CSV import. Save the dataset and run an analysis. Approve the report, apply a program filter, and download the aggregate CSV. Time a hosted analysis with 150 synthetic responses and confirm the completed run shows candidates.
4. Follow the research cutover checklist before importing collected responses. After cutover, use the local preview to rehearse with synthetic data. [Research cutover checklist](docs/backend-ml-todo.md#b6--integrate-deploy-and-prepare-the-defense-dataset)

For a temporary public presentation in research mode, verify the approved report uses the intended dataset before setting `PUBLIC_RESEARCH_REPORT=true` in Render. Visitors can view exact dashboard counts and download an aggregate CSV that suppresses small counts. Researcher tools require sign-in. To end public access, remove the setting or set it to `false` and redeploy.

## Development references

- [Development checklist](TODO.md)
- [Frontend and backend handoff](docs/frontend-backend-contract.md)
