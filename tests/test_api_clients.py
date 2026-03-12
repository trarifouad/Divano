"""
API Client Tests - Test all client endpoints using FastAPI TestClient
"""

import os
import sys
import unittest
from fastapi.testclient import TestClient

# Adjust path to include the root project folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from server.main import app


class TestClientAPI(unittest.TestCase):
    """Test suite for client management API"""

    @classmethod
    def setUpClass(cls):
        """Setup before all tests"""
        cls.client = TestClient(app)
        cls.test_phone = "+213555888888"  # Unique test phone
        cls.test_name = "Test API Unit"

    def test_01_get_stats(self):
        """Test GET /api/v1/clients/stats"""
        response = self.client.get("/api/v1/clients/stats")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("total_clients", data)
        self.assertIn("active_clients", data)
        self.assertIn("inactive_clients", data)

    def test_02_create_client(self):
        """Test POST /api/v1/clients/ (Create)"""
        # Delete if exists from previous failed run
        search_res = self.client.get(f"/api/v1/clients/?search={self.test_phone}")
        if search_res.status_code == 200 and search_res.json():
            existing_id = search_res.json()[0]["id"]
            self.client.delete(f"/api/v1/clients/{existing_id}")

        new_client = {
            "full_name": self.test_name,
            "phone": self.test_phone,
            "notes": "Unit test client",
        }
        response = self.client.post("/api/v1/clients/", json=new_client)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["full_name"], self.test_name)
        self.assertEqual(data["phone"], self.test_phone)
        self.assertIn("phone_display", data)
        self.__class__.created_client_id = data["id"]

    def test_03_get_single_client(self):
        """Test GET /api/v1/clients/{id}"""
        client_id = getattr(self, "created_client_id", None)
        if not client_id:
            self.skipTest("Client was not created")

        response = self.client.get(f"/api/v1/clients/{client_id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["full_name"], self.test_name)

    def test_04_update_client(self):
        """Test PUT /api/v1/clients/{id} (Update)"""
        client_id = getattr(self, "created_client_id", None)
        if not client_id:
            self.skipTest("Client was not created")

        payload = {"notes": "Updated through unit test"}
        response = self.client.put(f"/api/v1/clients/{client_id}", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["notes"], "Updated through unit test")

    def test_05_toggle_status(self):
        """Test PATCH /api/v1/clients/{id}/toggle-status"""
        client_id = getattr(self, "created_client_id", None)
        if not client_id:
            self.skipTest("Client was not created")

        # Initial status is True (active)
        # 1st toggle: Inactivate
        response = self.client.patch(f"/api/v1/clients/{client_id}/toggle-status")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["is_active"])

        # 2nd toggle: Reactivate
        response = self.client.patch(f"/api/v1/clients/{client_id}/toggle-status")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["is_active"])

    def test_06_get_history(self):
        """Test GET /api/v1/clients/{id}/history"""
        client_id = getattr(self, "created_client_id", None)
        if not client_id:
            self.skipTest("Client was not created")

        response = self.client.get(f"/api/v1/clients/{client_id}/history")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("client", data)
        self.assertIn("stats", data)
        self.assertIn("reservations", data)

    def test_07_delete_client(self):
        """Test DELETE /api/v1/clients/{id} (Cleanup)"""
        client_id = getattr(self, "created_client_id", None)
        if not client_id:
            self.skipTest("Client was not created")

        response = self.client.delete(f"/api/v1/clients/{client_id}")
        self.assertEqual(response.status_code, 200)
        # Should be a hard delete since it's a new client with no reservations
        self.assertEqual(response.json()["mode"], "hard_delete")


if __name__ == "__main__":
    unittest.main()
