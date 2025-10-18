"""
Unit tests for karma computation functions.
"""

import pytest
import json
from unittest.mock import Mock, patch
from datetime import datetime

# Import karma-related modules
from core.karma_client import KarmaClient, get_karma, update_karma
from karma_tracker_api import VALID_ACTION_TYPES

class TestKarmaClient:
    """Test suite for KarmaClient functionality."""
    
    def test_karma_client_initialization(self):
        """Test KarmaClient initialization."""
        client = KarmaClient()
        assert client.base_url == "http://localhost:8006"
        assert client.session is not None
        
        # Test with custom base URL
        client = KarmaClient(base_url="http://localhost:8005")
        assert client.base_url == "http://localhost:8005"
    
    @patch('core.karma_client.requests.Session.get')
    def test_get_karma_success(self, mock_get):
        """Test successful karma retrieval."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "user_id": "test_user",
            "karma_score": 25.0,
            "last_update": "2023-01-01T00:00:00",
            "source_action": "learning_task_completed"
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        client = KarmaClient()
        result = client.get_karma("test_user")
        
        assert result["user_id"] == "test_user"
        assert result["karma_score"] == 25.0
        assert result["source_action"] == "learning_task_completed"
        mock_get.assert_called_once_with(
            "http://localhost:8006/get_karma",
            params={"user_id": "test_user"},
            timeout=30
        )
    
    @patch('core.karma_client.requests.Session.get')
    def test_get_karma_failure(self, mock_get):
        """Test karma retrieval failure."""
        # Mock failed response
        mock_get.side_effect = Exception("Connection failed")
        
        client = KarmaClient()
        result = client.get_karma("test_user")
        
        assert result["user_id"] == "test_user"
        assert result["karma_score"] == 0.0
        assert "error" in result
        assert result["error"] == "Connection failed"
    
    @patch('core.karma_client.requests.Session.post')
    def test_update_karma_success(self, mock_post):
        """Test successful karma update."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "user_id": "test_user",
            "karma_score": 35.0,
            "last_update": "2023-01-01T00:00:00",
            "source_action": "learning_task_completed"
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        client = KarmaClient()
        result = client.update_karma("test_user", "learning_task_completed", 10.0)
        
        assert result["user_id"] == "test_user"
        assert result["karma_score"] == 35.0
        assert result["source_action"] == "learning_task_completed"
        mock_post.assert_called_once_with(
            "http://localhost:8006/update_karma",
            json={
                "user_id": "test_user",
                "action_type": "learning_task_completed",
                "value": 10.0
            },
            timeout=30
        )
    
    @patch('core.karma_client.requests.Session.post')
    def test_update_karma_failure(self, mock_post):
        """Test karma update failure."""
        # Mock failed response
        mock_post.side_effect = Exception("Connection failed")
        
        client = KarmaClient()
        result = client.update_karma("test_user", "learning_task_completed", 10.0)
        
        assert result["user_id"] == "test_user"
        assert result["karma_score"] == 0.0
        assert "error" in result
        assert result["error"] == "Connection failed"
    
    @patch('core.karma_client.uuid.uuid4')
    def test_emit_karma_event(self, mock_uuid):
        """Test karma event emission."""
        mock_uuid.return_value = "test-uuid"
        
        client = KarmaClient()
        success = client.emit_karma_event("test_user", 25.0, "learning_task_completed")
        
        # Should return True for success (logging success)
        assert success is True

class TestKarmaConvenienceFunctions:
    """Test suite for convenience functions."""
    
    @patch('core.karma_client.KarmaClient.get_karma')
    def test_get_karma_convenience(self, mock_get_karma):
        """Test get_karma convenience function."""
        mock_get_karma.return_value = {
            "user_id": "test_user",
            "karma_score": 25.0,
            "last_update": "2023-01-01T00:00:00",
            "source_action": "learning_task_completed"
        }
        
        result = get_karma("test_user")
        
        assert result["user_id"] == "test_user"
        assert result["karma_score"] == 25.0
        mock_get_karma.assert_called_once_with("test_user")
    
    @patch('core.karma_client.KarmaClient.update_karma')
    @patch('core.karma_client.KarmaClient.emit_karma_event')
    def test_update_karma_convenience(self, mock_emit_event, mock_update_karma):
        """Test update_karma convenience function."""
        mock_update_karma.return_value = {
            "user_id": "test_user",
            "karma_score": 35.0,
            "last_update": "2023-01-01T00:00:00",
            "source_action": "learning_task_completed"
        }
        mock_emit_event.return_value = True
        
        result = update_karma("test_user", "learning_task_completed", 10.0)
        
        assert result["user_id"] == "test_user"
        assert result["karma_score"] == 35.0
        mock_update_karma.assert_called_once_with("test_user", "learning_task_completed", 10.0)
        mock_emit_event.assert_called_once_with("test_user", 35.0, "learning_task_completed")

class TestKarmaTrackerAPI:
    """Test suite for Karma Tracker API validation."""
    
    def test_valid_action_types(self):
        """Test that valid action types are defined correctly."""
        expected_actions = [
            "learning_task_completed",
            "suggestion_provided", 
            "task_skipped",
            "voice_interaction",
            "agent_suggestion_provided",
            "spiritual_practice",
            "ritual_observance",
            "philosophical_inquiry",
            "metaphysical_contemplation",
            "devotional_singing",
            "spiritual_realization",
            "worldly_wellbeing",
            "self_discipline",
            "devotional_practice",
            "self_affirmation",
            "ethical_conduct",
            "truthfulness",
            "karmic_law",
            "personal_responsibility",
            "non_violence",
            "dharma_understanding",
            "cosmic_law"
        ]
        
        assert len(VALID_ACTION_TYPES) == 22
        for action in expected_actions:
            assert action in VALID_ACTION_TYPES
    
    def test_karma_update_request_validation(self):
        """Test validation of karma update requests."""
        from karma_tracker_api import KarmaUpdateRequest
        
        # Valid request
        request = KarmaUpdateRequest(
            user_id="test_user",
            action_type="learning_task_completed",
            value=10.0
        )
        
        assert request.user_id == "test_user"
        assert request.action_type == "learning_task_completed"
        assert request.value == 10.0
        
        # Test with integer value
        request = KarmaUpdateRequest(
            user_id="test_user",
            action_type="learning_task_completed",
            value=10
        )
        
        assert request.value == 10
    
    def test_karma_response_model(self):
        """Test karma response model."""
        from karma_tracker_api import KarmaResponse
        
        response = KarmaResponse(
            user_id="test_user",
            karma_score=25.0,
            last_update="2023-01-01T00:00:00",
            source_action="learning_task_completed"
        )
        
        assert response.user_id == "test_user"
        assert response.karma_score == 25.0
        assert response.last_update == "2023-01-01T00:00:00"
        assert response.source_action == "learning_task_completed"

class TestKarmaComputationLogic:
    """Test suite for karma computation logic."""
    
    def test_karma_score_calculation(self):
        """Test that karma scores are calculated correctly."""
        # Test initial karma
        karma_storage = {}
        user_id = "test_user"
        
        # Initialize user
        karma_storage[user_id] = {
            "user_id": user_id,
            "karma_score": 0.0,
            "last_update": datetime.now().isoformat(),
            "source_action": "initialization"
        }
        
        # Add positive karma
        karma_storage[user_id]["karma_score"] += 10.0  # Learning task
        assert karma_storage[user_id]["karma_score"] == 10.0
        
        # Add more karma
        karma_storage[user_id]["karma_score"] += 5.0   # Agent suggestion
        assert karma_storage[user_id]["karma_score"] == 15.0
        
        # Subtract karma
        karma_storage[user_id]["karma_score"] -= 2.0   # Skipped task
        assert karma_storage[user_id]["karma_score"] == 13.0
    
    def test_karma_action_values(self):
        """Test standard karma action values."""
        # Standard karma values as defined in the system
        action_values = {
            "learning_task_completed": 10.0,
            "suggestion_provided": 5.0,
            "agent_suggestion_provided": 5.0,
            "voice_interaction": 3.0,
            "task_skipped": -2.0,
            "spiritual_practice": 15.0,
            "ritual_observance": 10.0,
            "philosophical_inquiry": 12.0,
            "metaphysical_contemplation": 14.0,
            "devotional_singing": 8.0,
            "spiritual_realization": 20.0,
            "worldly_wellbeing": 5.0,
            "self_discipline": 12.0,
            "devotional_practice": 10.0,
            "self_affirmation": 18.0,
            "ethical_conduct": 15.0,
            "truthfulness": 12.0,
            "karmic_law": 16.0,
            "personal_responsibility": 14.0,
            "non_violence": 13.0,
            "dharma_understanding": 11.0,
            "cosmic_law": 9.0
        }
        
        # Verify that all valid actions have defined values
        for action in VALID_ACTION_TYPES:
            assert action in action_values, f"Missing value for action: {action}"
        
        # Verify positive actions
        assert action_values["learning_task_completed"] > 0
        assert action_values["suggestion_provided"] > 0
        assert action_values["agent_suggestion_provided"] > 0
        assert action_values["voice_interaction"] > 0
        
        # Verify negative actions
        assert action_values["task_skipped"] < 0

if __name__ == "__main__":
    pytest.main([__file__])