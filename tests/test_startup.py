import unittest
from unittest.mock import patch

from app import create_app


TEST_SETTINGS = {
    "APP_ENVIRONMENT": "test",
    "SECRET_KEY": "unit-test-secret",
    "DATABASE_URL": "postgresql://db.example.invalid/study",
    "SUPABASE_URL": "https://auth.example.invalid",
    "SUPABASE_PUBLISHABLE_KEY": "unit-test-publishable-key",
}


class StartupTests(unittest.TestCase):
    def test_health_returns_only_status(self):
        with patch.dict("os.environ", TEST_SETTINGS, clear=True):
            response = create_app().test_client().get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_rejects_missing_settings(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "DATABASE_URL"):
                create_app()

    def test_rejects_unknown_environment(self):
        with patch.dict("os.environ", {**TEST_SETTINGS, "APP_ENVIRONMENT": "demo"}):
            with self.assertRaisesRegex(RuntimeError, "must be test or research"):
                create_app()
