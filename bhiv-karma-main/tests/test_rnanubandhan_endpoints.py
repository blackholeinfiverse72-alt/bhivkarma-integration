"""
Integration tests for Rnanubandhan endpoints in Karma Tracker API.
"""

import pytest
import json

# Import app and TestClient inside the fixture to avoid import issues
def get_karma_app():
    from karma_tracker_api import app
    return app

def get_test_client():
    from fastapi.testclient import TestClient
    return TestClient

class TestRnanubandhanEndpoints:
    """Test suite for Rnanubandhan API endpoints."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the Karma Tracker API."""
        app = get_karma_app()
        TestClient = get_test_client()
        return TestClient(app)
    
    def test_create_rnanubandhan_debt(self, client):
        """Test creating a karmic debt record."""
        debt_data = {
            "source_user": "debtor_user",
            "target_user": "creditor_user",
            "debt_type": "karmic_debt",
            "karma_balance": -10.0,
            "description": "Test debt record",
            "source_action": "negative_action"
        }
        
        response = client.post("/rnanubandhan/create", json=debt_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["source_user"] == "debtor_user"
        assert data["target_user"] == "creditor_user"
        assert data["debt_type"] == "karmic_debt"
        assert data["karma_balance"] == -10.0
        assert data["description"] == "Test debt record"
        assert data["status"] == "active"
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_rnanubandhan_debt_invalid_type(self, client):
        """Test creating a debt with invalid debt type."""
        debt_data = {
            "source_user": "debtor_user",
            "target_user": "creditor_user",
            "debt_type": "invalid_debt_type",
            "karma_balance": -10.0
        }
        
        # This should still work as the system accepts any debt type
        response = client.post("/rnanubandhan/create", json=debt_data)
        assert response.status_code == 200
    
    def test_resolve_rnanubandhan_debt(self, client):
        """Test resolving a karmic debt."""
        # First create a debt
        debt_data = {
            "source_user": "debtor_user",
            "target_user": "creditor_user",
            "debt_type": "karmic_debt",
            "karma_balance": -15.0
        }
        
        create_response = client.post("/rnanubandhan/create", json=debt_data)
        assert create_response.status_code == 200
        created_debt = create_response.json()
        
        # Now resolve the debt
        resolve_data = {
            "debt_id": created_debt["_id"],
            "resolution_method": "karma_repayment"
        }
        
        resolve_response = client.post("/rnanubandhan/resolve", json=resolve_data)
        assert resolve_response.status_code == 200
        resolve_result = resolve_response.json()
        
        assert resolve_result["status"] == "success"
        assert "debt_record" in resolve_result
    
    def test_resolve_nonexistent_debt(self, client):
        """Test resolving a non-existent debt."""
        resolve_data = {
            "debt_id": "non-existent-id",
            "resolution_method": "karma_repayment"
        }
        
        response = client.post("/rnanubandhan/resolve", json=resolve_data)
        assert response.status_code == 404
    
    def test_transfer_rnanubandhan_debt(self, client):
        """Test transferring a karmic debt."""
        # First create a debt
        debt_data = {
            "source_user": "debtor_user",
            "target_user": "creditor1",
            "debt_type": "karmic_debt",
            "karma_balance": -10.0
        }
        
        create_response = client.post("/rnanubandhan/create", json=debt_data)
        assert create_response.status_code == 200
        created_debt = create_response.json()
        
        # Now transfer the debt
        transfer_data = {
            "debt_id": created_debt["_id"],
            "new_target_user": "creditor2"
        }
        
        transfer_response = client.post("/rnanubandhan/transfer", json=transfer_data)
        assert transfer_response.status_code == 200
        transfer_result = transfer_response.json()
        
        assert transfer_result["status"] == "success"
        assert "debt_record" in transfer_result
    
    def test_transfer_nonexistent_debt(self, client):
        """Test transferring a non-existent debt."""
        transfer_data = {
            "debt_id": "non-existent-id",
            "new_target_user": "new_creditor"
        }
        
        response = client.post("/rnanubandhan/transfer", json=transfer_data)
        assert response.status_code == 404
    
    def test_view_rnanubandhan_debts(self, client):
        """Test viewing karmic debts for a user."""
        # Create test debts
        debt1_data = {
            "source_user": "user1",
            "target_user": "user2",
            "debt_type": "karmic_debt",
            "karma_balance": -15.0,
            "description": "Debt from user1 to user2"
        }
        
        debt2_data = {
            "source_user": "user3",
            "target_user": "user1",
            "debt_type": "service_debt",
            "karma_balance": 5.0,
            "description": "Debt from user3 to user1"
        }
        
        client.post("/rnanubandhan/create", json=debt1_data)
        client.post("/rnanubandhan/create", json=debt2_data)
        
        # View debts for user1
        response = client.get("/rnanubandhan/view/user1")
        assert response.status_code == 200
        user_debts = response.json()
        
        assert "debts_owed" in user_debts
        assert "debts_due" in user_debts
        
        # Check that we have the expected debts
        assert len(user_debts["debts_owed"]) == 1
        assert len(user_debts["debts_due"]) == 1
        
        # Verify debt details
        owed_debt = user_debts["debts_owed"][0]
        due_debt = user_debts["debts_due"][0]
        
        assert owed_debt["source_user"] == "user1"
        assert owed_debt["target_user"] == "user2"
        assert owed_debt["karma_balance"] == -15.0
        
        assert due_debt["source_user"] == "user3"
        assert due_debt["target_user"] == "user1"
        assert due_debt["karma_balance"] == 5.0
    
    def test_get_rnanubandhan_summary(self, client):
        """Test getting karmic debt summary for a user."""
        # Create test debts
        debt1_data = {
            "source_user": "test_user",
            "target_user": "creditor1",
            "debt_type": "karmic_debt",
            "karma_balance": -15.0
        }
        
        debt2_data = {
            "source_user": "creditor2",
            "target_user": "test_user",
            "debt_type": "service_debt",
            "karma_balance": 8.0
        }
        
        client.post("/rnanubandhan/create", json=debt1_data)
        client.post("/rnanubandhan/create", json=debt2_data)
        
        # Get summary for test_user
        response = client.get("/rnanubandhan/summary/test_user")
        assert response.status_code == 200
        summary = response.json()
        
        assert summary["user_id"] == "test_user"
        assert summary["total_karma_owed"] == 15.0
        assert summary["total_karma_due"] == 8.0
        assert summary["net_karma_balance"] == -7.0  # 8.0 - 15.0
        assert summary["active_debts_owed"] == 1
        assert summary["active_debts_due"] == 1
        
        # Check karmic status
        assert summary["karmic_status"] in [
            "karmically_blessed",
            "karmically_positive", 
            "karmically_balanced",
            "karmically_burdened",
            "karmically_heavily_burdened"
        ]

if __name__ == "__main__":
    pytest.main([__file__])