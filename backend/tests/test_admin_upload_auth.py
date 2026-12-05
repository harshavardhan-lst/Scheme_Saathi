import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.utils.dependencies import get_current_user


class AdminUploadAuthorizationTests(unittest.TestCase):
    def tearDown(self):
        app.dependency_overrides.clear()

    def test_upload_rejects_authenticated_non_admin(self):
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(email="citizen@example.com")
        payload = {
            "title": "Sample notice",
            "content_type": "notice",
            "source_language": "en",
        }
        with patch.dict(os.environ, {"ADMIN_EMAILS": "admin@example.com"}):
            response = TestClient(app).post(
                "/admin/sources",
                data=payload,
                files={"file": ("notice.txt", b"Notice text", "text/plain")},
            )

        self.assertEqual(response.status_code, 403)

    def test_upload_fails_closed_when_admin_allowlist_is_empty(self):
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(email="admin@example.com")
        payload = {
            "title": "Sample notice",
            "content_type": "notice",
            "source_language": "en",
        }
        with patch.dict(os.environ, {"ADMIN_EMAILS": ""}):
            response = TestClient(app).post(
                "/admin/sources",
                data=payload,
                files={"file": ("notice.txt", b"Notice text", "text/plain")},
            )

        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()
