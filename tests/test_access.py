import re
import unittest
from unittest.mock import MagicMock, patch
from uuid import UUID

from jinja2 import DictLoader
from psycopg import OperationalError

from app import create_app
from app.access import authenticate
from test_startup import TEST_SETTINGS


RESEARCHER_ID = UUID("a9d7cd0f-2d93-4d57-bc8c-23802dc40e5c")
EMAIL = "researcher@example.invalid"
PASSWORD = "local-auth-test-password"
TEST_TEMPLATES = {
    "signin.html": """
        <h1>Researcher sign-in</h1>
        <input name="csrf_token" value="{{ page.csrf_token }}">
        <input name="email" value="{{ form.email }}">
        {{ form.error or "" }}
    """,
    "workspace.html": """
        <h1>Research workspace</h1>
        <input name="csrf_token" value="{{ page.csrf_token }}">
        <p>Signed in: {{ page.signed_in }}</p>
        <p>Datasets: {{ datasets | length }}</p>
        <p>Runs: {{ runs | length }}</p>
        {% for dataset in datasets %}
            <p>{{ dataset.label }} {{ dataset.valid_rows }} {{ dataset.questionnaire_version }}</p>
        {% endfor %}
        {% for run in runs %}
            <p>{{ run.label }} {{ run.dataset_id }} {{ run.status }}</p>
        {% endfor %}
    """,
}


class AccessTests(unittest.TestCase):
    def setUp(self):
        with patch.dict("os.environ", TEST_SETTINGS, clear=True):
            self.app = create_app()
        self.app.testing = True
        self.app.jinja_loader = DictLoader(TEST_TEMPLATES)
        self.client = self.app.test_client()
        self.phase = "test"
        self.member_active = True
        self.datasets = []
        self.runs = []

        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.execute.side_effect = self.database_query
        self.connect = self.enterContext(
            patch("app.database.psycopg.connect", return_value=connection)
        )
        self.authenticate = self.enterContext(
            patch("app.access.authenticate", return_value=RESEARCHER_ID)
        )

    def database_query(self, statement, params=None):
        cursor = MagicMock()
        if "study_habits.published_report" in statement:
            cursor.fetchone.return_value = (self.phase,)
        elif "study_habits.researchers" in statement:
            if not params or str(params[0]) != str(RESEARCHER_ID):
                raise AssertionError("Membership lookup must use the authenticated user ID.")
            cursor.fetchone.return_value = (
                None if self.member_active is None else (self.member_active,)
            )
        elif "study_habits.datasets" in statement:
            cursor.fetchall.return_value = self.datasets
        elif "study_habits.analysis_runs" in statement:
            cursor.fetchall.return_value = self.runs
        else:
            raise AssertionError("Unexpected database query in access flow.")
        return cursor

    def csrf_token(self, path):
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        token = re.search(rb'name="csrf_token" value="([^"]+)"', response.data)
        self.assertIsNotNone(token)
        return token.group(1).decode()

    def sign_in(self):
        return self.client.post(
            "/login",
            data={
                "email": EMAIL,
                "password": PASSWORD,
                "csrf_token": self.csrf_token("/login"),
            },
        )

    def assert_login_redirect(self, response):
        self.assertIn(response.status_code, (302, 303))
        self.assertEqual(response.headers["Location"], "/login")

    def test_approved_researcher_can_open_workspace_and_sign_out(self):
        response = self.sign_in()
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["Location"], "/research")

        workspace = self.client.get("/research")
        self.assertEqual(workspace.status_code, 200)
        self.assertTrue(workspace.cache_control.no_store)
        self.assertIn(b"Signed in: True", workspace.data)
        self.assertIn(b"Datasets: 0", workspace.data)
        self.assertIn(b"Runs: 0", workspace.data)

        response = self.client.post("/logout", data={"csrf_token": self.csrf_token("/research")})
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["Location"], "/login")
        self.assert_login_redirect(self.client.get("/research"))

    def test_anonymous_visitor_cannot_open_workspace(self):
        self.assert_login_redirect(self.client.get("/research"))

    def test_workspace_renders_recent_dataset_and_run(self):
        dataset_id = UUID("6dd267a2-09bc-487d-bf0c-168312d9609c")
        run_id = UUID("9916b87e-8c81-4fca-9140-d01ce12724f0")
        self.datasets = [(dataset_id, 34, "v1")]
        self.runs = [(run_id, dataset_id, "complete")]
        self.assertEqual(self.sign_in().status_code, 303)

        response = self.client.get("/research")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Dataset 6dd267a2 34 v1", response.data)
        self.assertIn(b"Run 9916b87e 6dd267a2-09bc-487d-bf0c-168312d9609c complete", response.data)

    def test_authentication_error_keeps_email_and_hides_password(self):
        self.authenticate.return_value = None
        response = self.sign_in()
        self.assertEqual(response.status_code, 422)
        self.assertIn(EMAIL.encode(), response.data)
        self.assertNotIn(PASSWORD.encode(), response.data)
        self.assert_login_redirect(self.client.get("/research"))

    def test_supabase_invalid_credentials_response_reaches_sign_in_form(self):
        self.authenticate.side_effect = authenticate
        with patch("app.access.HTTPSConnection") as upstream:
            response = upstream.return_value.getresponse.return_value
            response.status = 400
            response.read.return_value = b'{"error_code":"invalid_credentials","msg":"Invalid login credentials"}'

            result = self.sign_in()

        self.assertEqual(result.status_code, 422)
        self.assertIn(b"Sign-in failed.", result.data)
        self.assert_login_redirect(self.client.get("/research"))

    def test_supabase_account_without_research_membership_is_forbidden(self):
        self.member_active = None
        response = self.sign_in()
        self.assertEqual(response.status_code, 403)
        self.assert_login_redirect(self.client.get("/research"))

    def test_membership_is_checked_again_after_sign_in(self):
        self.assertEqual(self.sign_in().status_code, 303)

        self.member_active = False
        response = self.client.get("/research")
        self.assertEqual(response.status_code, 403)
        self.assertNotIn(b"Research workspace", response.data)

    def test_csrf_is_required_on_sign_in_and_sign_out(self):
        self.csrf_token("/login")
        for token in ("invalid", "malformé"):
            with self.subTest(token=token):
                result = self.client.post(
                    "/login", data={"email": EMAIL, "password": PASSWORD, "csrf_token": token}
                )
                self.assertEqual(result.status_code, 400)
        self.assert_login_redirect(self.client.get("/research"))

        self.assertEqual(self.sign_in().status_code, 303)
        self.assertEqual(self.client.post("/logout").status_code, 400)
        self.assertEqual(self.client.get("/research").status_code, 200)

    def test_workspace_fails_closed_when_project_phase_changes(self):
        self.assertEqual(self.sign_in().status_code, 303)

        self.phase = "research"
        response = self.client.get("/research")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn(b"Research workspace", response.data)

    def test_workspace_fails_closed_when_database_is_unavailable(self):
        self.assertEqual(self.sign_in().status_code, 303)

        self.connect.side_effect = OperationalError("private database connection details")
        response = self.client.get("/research")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn(b"private database connection details", response.data)

    def test_researcher_can_sign_out_during_a_database_outage(self):
        self.assertEqual(self.sign_in().status_code, 303)
        token = self.csrf_token("/research")

        self.connect.side_effect = OperationalError("database temporarily unavailable")
        response = self.client.post("/logout", data={"csrf_token": token})
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["Location"], "/login")
        self.connect.side_effect = None
        self.assert_login_redirect(self.client.get("/research"))
