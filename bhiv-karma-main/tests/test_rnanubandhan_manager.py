"""
Unit tests for Rnanubandhan Manager.
"""

import pytest
import json
from unittest.mock import Mock, patch
from datetime import datetime
from utils.rnanubandhan_manager import RnanubandhanManager, create_karmic_debt, get_user_karmic_debts

class TestRnanubandhanManager:
    """Test suite for RnanubandhanManager functionality."""
    
    def test_manager_initialization(self):
        """Test RnanubandhanManager initialization."""
        manager = RnanubandhanManager()
        assert manager is not None
        assert hasattr(manager, 'schema')
        assert isinstance(manager.schema, dict)
        assert hasattr(manager, 'debt_storage')
        assert isinstance(manager.debt_storage, dict)
    
    def test_load_schema_success(self):
        """Test successful loading of Rnanubandhan schema."""
        import os
        schema_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "rnanubandhan_schema.json")
        manager = RnanubandhanManager(schema_path)
        schema = manager._load_schema()
        
        # Check that the main structure exists
        assert "rnanubandhan" in schema
        assert "debt_types" in schema["rnanubandhan"]
        assert "resolution_methods" in schema["rnanubandhan"]
        
        # Check that specific debt types exist
        debt_types = schema["rnanubandhan"]["debt_types"]
        assert "karmic_debt" in debt_types
        assert "moral_obligation" in debt_types
        assert "spiritual_debt" in debt_types
    
    def test_load_schema_file_not_found(self):
        """Test loading schema when file is not found."""
        manager = RnanubandhanManager("nonexistent/file.json")
        schema = manager._load_schema()
        
        # Should return default schema
        assert "rnanubandhan" in schema
        assert "debt_types" in schema["rnanubandhan"]
    
    def test_create_debt_record(self):
        """Test creating a debt record."""
        manager = RnanubandhanManager()
        
        # Clear storage for clean test
        manager.debt_storage.clear()
        
        debt_record = manager.create_debt_record(
            source_user="debtor_user",
            target_user="creditor_user",
            debt_type="karmic_debt",
            karma_balance=-10.0,
            description="Test debt record",
            source_action="negative_action"
        )
        
        # Check record structure
        assert "_id" in debt_record
        assert debt_record["source_user"] == "debtor_user"
        assert debt_record["target_user"] == "creditor_user"
        assert debt_record["debt_type"] == "karmic_debt"
        assert debt_record["karma_balance"] == -10.0
        assert debt_record["description"] == "Test debt record"
        assert debt_record["source_action"] == "negative_action"
        assert debt_record["status"] == "active"
        assert "created_at" in debt_record
        assert "updated_at" in debt_record
        
        # Check that it's stored
        assert len(manager.debt_storage) == 1
        stored_record = list(manager.debt_storage.values())[0]
        assert stored_record["_id"] == debt_record["_id"]
    
    def test_get_user_debts(self):
        """Test getting user debts."""
        manager = RnanubandhanManager()
        
        # Clear storage for clean test
        manager.debt_storage.clear()
        
        # Create test debts
        debt1 = manager.create_debt_record(
            source_user="user1",
            target_user="user2",
            debt_type="karmic_debt",
            karma_balance=-15.0
        )
        
        debt2 = manager.create_debt_record(
            source_user="user3",
            target_user="user1",
            debt_type="service_debt",
            karma_balance=5.0
        )
        
        # Get debts for user1
        user_debts = manager.get_user_debts("user1")
        
        assert "debts_owed" in user_debts
        assert "debts_due" in user_debts
        
        # Check debts owed (user1 owes user2)
        assert len(user_debts["debts_owed"]) == 1
        assert user_debts["debts_owed"][0]["_id"] == debt1["_id"]
        
        # Check debts due (user3 owes user1)
        assert len(user_debts["debts_due"]) == 1
        assert user_debts["debts_due"][0]["_id"] == debt2["_id"]
    
    def test_get_debt_by_id(self):
        """Test getting a specific debt by ID."""
        manager = RnanubandhanManager()
        
        # Clear storage for clean test
        manager.debt_storage.clear()
        
        # Create test debt
        debt_record = manager.create_debt_record(
            source_user="debtor",
            target_user="creditor",
            debt_type="karmic_debt",
            karma_balance=-10.0
        )
        
        debt_id = debt_record["_id"]
        
        # Get debt by ID
        retrieved_debt = manager.get_debt_by_id(debt_id)
        assert retrieved_debt is not None
        assert retrieved_debt["_id"] == debt_id
        
        # Try to get non-existent debt
        non_existent = manager.get_debt_by_id("non-existent-id")
        assert non_existent is None
    
    def test_resolve_debt(self):
        """Test resolving a debt."""
        manager = RnanubandhanManager()
        
        # Clear storage for clean test
        manager.debt_storage.clear()
        
        # Create test debt
        debt_record = manager.create_debt_record(
            source_user="debtor",
            target_user="creditor",
            debt_type="karmic_debt",
            karma_balance=-10.0
        )
        
        debt_id = debt_record["_id"]
        
        # Resolve debt
        result = manager.resolve_debt(debt_id, "karma_repayment")
        
        assert result["status"] == "success"
        assert "debt_record" in result
        
        # Check that debt is now resolved
        resolved_debt = manager.get_debt_by_id(debt_id)
        assert resolved_debt is not None
        assert resolved_debt["status"] == "resolved"
        assert resolved_debt["resolution_method"] == "karma_repayment"
        assert "resolved_at" in resolved_debt
    
    def test_resolve_nonexistent_debt(self):
        """Test resolving a non-existent debt."""
        manager = RnanubandhanManager()
        
        result = manager.resolve_debt("non-existent-id", "karma_repayment")
        
        assert result["status"] == "error"
        assert "not found" in result["message"]
    
    def test_transfer_debt(self):
        """Test transferring a debt."""
        manager = RnanubandhanManager()
        
        # Clear storage for clean test
        manager.debt_storage.clear()
        
        # Create test debt
        debt_record = manager.create_debt_record(
            source_user="debtor",
            target_user="creditor1",
            debt_type="karmic_debt",
            karma_balance=-10.0
        )
        
        debt_id = debt_record["_id"]
        
        # Transfer debt
        result = manager.transfer_debt(debt_id, "creditor2")
        
        assert result["status"] == "success"
        assert "debt_record" in result
        
        # Check that debt has new target user
        transferred_debt = manager.get_debt_by_id(debt_id)
        assert transferred_debt is not None
        assert transferred_debt["target_user"] == "creditor2"
        assert transferred_debt["target_user"] != "creditor1"
    
    def test_transfer_nonexistent_debt(self):
        """Test transferring a non-existent debt."""
        manager = RnanubandhanManager()
        
        result = manager.transfer_debt("non-existent-id", "new_creditor")
        
        assert result["status"] == "error"
        assert "not found" in result["message"]
    
    def test_get_debt_summary(self):
        """Test getting debt summary."""
        manager = RnanubandhanManager()
        
        # Clear storage for clean test
        manager.debt_storage.clear()
        
        # Create test debts
        manager.create_debt_record(
            source_user="test_user",
            target_user="creditor1",
            debt_type="karmic_debt",
            karma_balance=-15.0
        )
        
        manager.create_debt_record(
            source_user="creditor2",
            target_user="test_user",
            debt_type="service_debt",
            karma_balance=8.0
        )
        
        # Get summary
        summary = manager.get_debt_summary("test_user")
        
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
    
    def test_determine_karmic_status(self):
        """Test determining karmic status."""
        manager = RnanubandhanManager()
        
        # Test different karma balances
        assert manager._determine_karmic_status(15.0) == "karmically_blessed"
        assert manager._determine_karmic_status(5.0) == "karmically_positive"
        assert manager._determine_karmic_status(0.0) == "karmically_balanced"
        assert manager._determine_karmic_status(-5.0) == "karmically_burdened"
        assert manager._determine_karmic_status(-15.0) == "karmically_heavily_burdened"
    
    def test_adjust_karma_balance(self):
        """Test adjusting karma balance."""
        manager = RnanubandhanManager()
        
        result = manager.adjust_karma_balance("test_user", 10.0)
        
        assert result["status"] == "success"
        assert "test_user" in result["message"]
        assert "10.0" in result["message"]

class TestRnanubandhanConvenienceFunctions:
    """Test suite for convenience functions."""
    
    @patch('utils.rnanubandhan_manager.rnanubandhan_manager')
    def test_create_karmic_debt_convenience(self, mock_manager):
        """Test convenience function for creating karmic debt."""
        mock_debt_record = {"_id": "test-id", "source_user": "debtor"}
        mock_manager.create_debt_record.return_value = mock_debt_record
        
        result = create_karmic_debt(
            source_user="debtor",
            target_user="creditor",
            debt_type="karmic_debt",
            karma_balance=-10.0
        )
        
        assert result == mock_debt_record
        mock_manager.create_debt_record.assert_called_once_with(
            "debtor", "creditor", "karmic_debt", -10.0, "", ""
        )
    
    @patch('utils.rnanubandhan_manager.rnanubandhan_manager')
    def test_get_user_karmic_debts_convenience(self, mock_manager):
        """Test convenience function for getting user karmic debts."""
        mock_debts = {"debts_owed": [], "debts_due": []}
        mock_manager.get_user_debts.return_value = mock_debts
        
        result = get_user_karmic_debts("test_user")
        
        assert result == mock_debts
        mock_manager.get_user_debts.assert_called_once_with("test_user")

class TestRnanubandhanSchemaIntegration:
    """Test integration with actual Rnanubandhan schema file."""
    
    def test_rnanubandhan_schema_file_structure(self):
        """Test that the Rnanubandhan schema file has the correct structure."""
        import os
        # Load the actual file
        schema_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "rnanubandhan_schema.json")
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema = json.load(f)
        
        # Check main structure
        assert "rnanubandhan" in schema
        rnanubandhan = schema["rnanubandhan"]
        
        # Check schema section
        assert "schema" in rnanubandhan
        schema_def = rnanubandhan["schema"]
        assert "collection_name" in schema_def
        assert "fields" in schema_def
        
        # Check debt types
        assert "debt_types" in rnanubandhan
        debt_types = rnanubandhan["debt_types"]
        assert len(debt_types) > 0
        
        # Check a specific debt type
        assert "karmic_debt" in debt_types
        karmic_debt = debt_types["karmic_debt"]
        assert "description" in karmic_debt
        assert "karma_impact" in karmic_debt
        assert "resolution_methods" in karmic_debt
        
        # Check resolution methods
        assert "resolution_methods" in rnanubandhan
        resolution_methods = rnanubandhan["resolution_methods"]
        assert len(resolution_methods) > 0
        
        # Check a specific resolution method
        assert "karma_repayment" in resolution_methods
        karma_repayment = resolution_methods["karma_repayment"]
        assert "description" in karma_repayment
        assert "karma_multiplier" in karma_repayment
        assert "time_factor" in karma_repayment

if __name__ == "__main__":
    pytest.main([__file__])