import tempfile
import unittest
from pathlib import Path

from app import create_app


class SecurityLabTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = str(Path(self.temp_dir.name) / "test.db")
        self.app = create_app({"TESTING": True, "DATABASE": database, "SECRET_KEY": "test"})
        self.app.reset_db()
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def login_as_alice(self):
        return self.client.post(
            "/login", data={"username": "alice", "password": "alice123"}, follow_redirects=True
        )

    def test_sqli_is_reproducible_and_parameterized_query_blocks_it(self):
        payload = "' OR 1=1 -- "
        vulnerable = self.client.get("/lab/sqli/search", query_string={"mode": "vulnerable", "q": payload})
        secure = self.client.get("/lab/sqli/search", query_string={"mode": "secure", "q": payload})
        self.assertIn("3 条".encode("utf-8"), vulnerable.data)
        self.assertIn("0 条".encode("utf-8"), secure.data)

    def test_xss_is_encoded_in_secure_mode(self):
        payload = "<script>document.body.dataset.xss='triggered'</script>"
        vulnerable = self.client.post("/lab/xss/feedback", data={"mode": "vulnerable", "message": payload})
        secure = self.client.post("/lab/xss/feedback", data={"mode": "secure", "message": payload})
        self.assertIn(payload.encode(), vulnerable.data)
        self.assertIn(b"&lt;script&gt;", secure.data)
        self.assertNotIn(payload.encode(), secure.data)

    def test_idor_requires_resource_ownership_in_secure_mode(self):
        self.login_as_alice()
        vulnerable = self.client.get("/lab/idor/order/1002?mode=vulnerable")
        secure = self.client.get("/lab/idor/order/1002?mode=secure")
        self.assertIn("13800000002".encode(), vulnerable.data)
        self.assertEqual(secure.status_code, 403)

    def test_remote_request_is_denied(self):
        response = self.client.get("/", environ_base={"REMOTE_ADDR": "192.0.2.22"})
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main(verbosity=2)
