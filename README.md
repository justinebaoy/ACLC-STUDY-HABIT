# ACLC Study Habits Analysis System

Start from the [development checklist](TODO.md) and the [frontend and backend handoff](docs/frontend-backend-contract.md).

## Backend setup

Use the latest available Python 3.14 patch release and uv. The [`.python-version`](.python-version) file selects the same Python series for local development and Render. From the project root in PowerShell:

```powershell
uv sync --locked
Copy-Item .env.example .env
uv run python -m unittest discover -s tests -v
```

Fill in `.env` with your **test** Supabase project settings and a local session secret. For the initial process check, the tests supply their own dummy settings and run offline.

| Setting | Value for local integration |
| --- | --- |
| `APP_ENVIRONMENT` | `test` |
| `SECRET_KEY` | A randomly generated value, for example from `uv run python -c "import secrets; print(secrets.token_hex(32))"` |
| `DATABASE_URL` | Test project PostgreSQL connection string |
| `SUPABASE_URL` | Test project API URL |
| `SUPABASE_PUBLISHABLE_KEY` | Test project publishable key |

With the settings in place, start the server:

```powershell
uv run flask --app app run
```

In a second terminal, run `Invoke-RestMethod http://127.0.0.1:5000/health`. The response contains `status: ok` when Flask is running. This check verifies the process only. The database schema and live sign-in checks are the next work in [B1](docs/backend-ml-todo.md#b1--set-up-the-app-database-and-access-checks).
