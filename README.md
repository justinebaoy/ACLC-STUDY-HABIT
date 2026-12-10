# ACLC Study Habits Analysis System

Start from the [development checklist](TODO.md) and the [frontend and backend handoff](docs/frontend-backend-contract.md).

## Backend setup

Use the latest available Python 3.14 patch release and uv. The [`.python-version`](.python-version) file selects the same Python series for local development and Render. From the project root in PowerShell:

```powershell
uv sync --locked
Copy-Item .env.example .env
uv run python -m unittest discover -s tests -v
```

Fill in `.env` with the **single Supabase project's** settings and a local session secret. Start in `test` mode with mock data. Before the collected CSV is imported, follow the [cutover checklist](docs/backend-ml-todo.md#b6--integrate-deploy-and-prepare-the-defense-dataset). Keep using the local fixture preview for mock work after cutover. The startup tests supply dummy settings and run offline.

| Setting | Value for local integration |
| --- | --- |
| `APP_ENVIRONMENT` | `test` |
| `SECRET_KEY` | A randomly generated value, for example from `uv run python -c "import secrets; print(secrets.token_hex(32))"` |
| `DATABASE_URL` | Supabase project PostgreSQL connection string |
| `SUPABASE_URL` | Supabase project API URL |
| `SUPABASE_PUBLISHABLE_KEY` | Supabase project publishable key |

With the settings in place, start the server:

```powershell
uv run flask --app app run
```

In a second terminal, run `Invoke-RestMethod http://127.0.0.1:5000/health`. The response contains `status: ok` when Flask is running. This checks the Flask process.

## Initial database migration

With `APP_ENVIRONMENT=test` and the single Supabase project configured in `.env`, apply the initial migration once:

```powershell
uv run --locked python -m app.database_setup --apply
```

To check an existing installation, run the same command without `--apply`. The check connects to PostgreSQL, verifies access restrictions on the `study_habits` schema, and reports the database phase and whether a report is current. Keep the schema outside the Supabase Data API's exposed schemas.

## Render test deployment

[render.yaml](render.yaml) defines one free Python web service using the locked uv environment and Gunicorn. It uses `/health` for process checks and manual deploys so the team can choose the tested commit. [Render Blueprint reference](https://render.com/docs/blueprint-spec)

1. In Render, connect the GitHub repository as a Blueprint and choose the branch containing the commit to test. Use `dev/backend` for the backend-only smoke test.
2. Enter `test` for `APP_ENVIRONMENT`, the existing Supabase Session pooler URI for `DATABASE_URL`, and the same project's API URL and publishable key. The Blueprint generates `SECRET_KEY`.
3. After deployment, check `/health` and open `/`. Complete sign-in, mock CSV upload, review, save, analysis, approval, program filtering, and CSV export. On the hosted service, time one successful analysis with 150 synthetic responses and confirm the completed run shows candidates.
4. After frontend integration, repeat the workflow with the final templates. Follow the [cutover checklist](docs/backend-ml-todo.md#b6--integrate-deploy-and-prepare-the-defense-dataset) before importing collected responses.

For a temporary public presentation in research mode, set `PUBLIC_RESEARCH_REPORT=true` in Render after verifying the approved report uses the intended dataset. This lets visitors view the dashboard and download the approved aggregate CSV. The same small-count disclosure rules apply, and researcher tools require sign-in. Remove the setting or set it to `false` and deploy to end public access.
