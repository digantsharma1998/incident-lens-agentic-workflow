import unittest

try:
    from fastapi.testclient import TestClient
    from incident_lens.api import app
except ImportError:
    TestClient = None
    app = None


@unittest.skipIf(TestClient is None, "FastAPI test dependencies are not installed")
class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_browser_demo(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("IncidentLens", response.text)

    def test_deterministic_analysis(self):
        response = self.client.post("/api/incidents/analyze", json={"case_id": "case_12", "mode": "deterministic"})
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["prediction"], "connection_pool_exhaustion")
        self.assertTrue(body["verified"])
        self.assertIn("HUMAN APPROVAL REQUIRED", body["report"])

    def test_missing_case(self):
        response = self.client.post("/api/incidents/analyze", json={"case_id": "case_99"})
        self.assertEqual(response.status_code, 404)

    def test_llm_mode_requires_key(self):
        response = self.client.post("/api/incidents/analyze", json={"case_id": "case_12", "mode": "llm"})
        self.assertEqual(response.status_code, 503)
        self.assertIn("OPENAI_API_KEY", response.json()["detail"])
