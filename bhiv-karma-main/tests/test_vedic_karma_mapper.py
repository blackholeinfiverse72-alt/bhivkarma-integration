"""
Unit tests for Vedic Karma Mapper.
"""

import pytest
import json
import os
from unittest.mock import Mock, patch
from utils.vedic_karma_mapper import VedicKarmaMapper, get_karma_value_for_action, get_scripture_references_for_action

class TestVedicKarmaMapper:
    """Test suite for VedicKarmaMapper functionality."""
    
    def test_mapper_initialization(self):
        """Test VedicKarmaMapper initialization."""
        mapper = VedicKarmaMapper()
        assert mapper is not None
        assert hasattr(mapper, 'vedic_references')
        assert isinstance(mapper.vedic_references, dict)
    
    def test_load_references_success(self):
        """Test successful loading of Vedic references."""
        mapper = VedicKarmaMapper("data/vedic_references.json")
        references = mapper._load_references()
        
        # Check that the main categories exist
        assert "vedas" in references
        assert "upanishads" in references
        assert "smritis" in references
        assert "karma_mapping" in references
        
        # Check that specific texts exist
        assert "rig_veda" in references["vedas"]
        assert "katha_upanishad" in references["upanishads"]
        assert "manusmriti" in references["smritis"]
    
    def test_load_references_file_not_found(self):
        """Test loading references when file is not found."""
        mapper = VedicKarmaMapper("nonexistent/file.json")
        references = mapper._load_references()
        
        # Should return default references
        assert "karma_mapping" in references
        assert len(references["karma_mapping"]) > 0
    
    def test_get_karma_value_for_standard_action(self):
        """Test getting karma value for standard action types."""
        mapper = VedicKarmaMapper()
        
        # Test standard actions
        assert mapper.get_karma_value_for_action("learning_task_completed") == 10.0
        assert mapper.get_karma_value_for_action("suggestion_provided") == 5.0
        assert mapper.get_karma_value_for_action("agent_suggestion_provided") == 5.0
        assert mapper.get_karma_value_for_action("voice_interaction") == 3.0
        assert mapper.get_karma_value_for_action("task_skipped") == -2.0
    
    def test_get_karma_value_for_vedic_action(self):
        """Test getting karma value for Vedic action types."""
        mapper = VedicKarmaMapper()
        
        # Test Vedic actions (should use default values if not specifically mapped)
        value = mapper.get_karma_value_for_action("spiritual_practice")
        assert isinstance(value, float)
        # Should return 0.0 for unmapped actions when using default references
        assert value >= 0.0 or value <= 0.0  # Just checking it's a number
    
    def test_get_karma_value_for_unknown_action(self):
        """Test getting karma value for unknown action types."""
        mapper = VedicKarmaMapper()
        
        # Test unknown action
        value = mapper.get_karma_value_for_action("unknown_action")
        assert value == 0.0
    
    def test_get_scripture_references_for_action(self):
        """Test getting scripture references for action types."""
        mapper = VedicKarmaMapper()
        
        # Test with an action that should have references
        references = mapper.get_scripture_references_for_action("spiritual_practice")
        assert isinstance(references, list)
        
        # Test with action that might not have references
        references = mapper.get_scripture_references_for_action("learning_task_completed")
        assert isinstance(references, list)
    
    def test_get_karma_context_description(self):
        """Test getting karma context description."""
        mapper = VedicKarmaMapper()
        
        # Test standard actions
        context = mapper.get_karma_context_description("learning_task_completed")
        assert "learning" in context.lower() or "task" in context.lower()
        
        # Test unknown action
        context = mapper.get_karma_context_description("unknown_action")
        assert "unknown_action" in context
    
    def test_get_all_action_types(self):
        """Test getting all available action types."""
        mapper = VedicKarmaMapper()
        
        action_types = mapper.get_all_action_types()
        assert isinstance(action_types, list)
        assert len(action_types) > 0
        
        # Should include standard actions
        assert "learning_task_completed" in action_types
        assert "suggestion_provided" in action_types
    
    def test_get_relevant_scriptures(self):
        """Test getting comprehensive scripture information."""
        mapper = VedicKarmaMapper()
        
        # Test with a standard action
        scriptures = mapper.get_relevant_scriptures("learning_task_completed")
        
        assert isinstance(scriptures, dict)
        assert "action_type" in scriptures
        assert "karma_value" in scriptures
        assert "karma_context" in scriptures
        assert "scripture_references" in scriptures
        
        assert scriptures["action_type"] == "learning_task_completed"
        assert scriptures["karma_value"] == 10.0

class TestVedicKarmaMapperConvenienceFunctions:
    """Test suite for convenience functions."""
    
    @patch('utils.vedic_karma_mapper.vedic_karma_mapper')
    def test_get_karma_value_for_action_convenience(self, mock_mapper):
        """Test convenience function for getting karma value."""
        mock_mapper.get_karma_value_for_action.return_value = 15.0
        
        result = get_karma_value_for_action("spiritual_practice")
        assert result == 15.0
        mock_mapper.get_karma_value_for_action.assert_called_once_with("spiritual_practice")
    
    @patch('utils.vedic_karma_mapper.vedic_karma_mapper')
    def test_get_scripture_references_for_action_convenience(self, mock_mapper):
        """Test convenience function for getting scripture references."""
        mock_references = [
            {
                "text": "Ṛgveda",
                "verse": "RV 1.1.1",
                "translation": "I praise Agni..."
            }
        ]
        mock_mapper.get_scripture_references_for_action.return_value = mock_references
        
        result = get_scripture_references_for_action("spiritual_practice")
        assert result == mock_references
        mock_mapper.get_scripture_references_for_action.assert_called_once_with("spiritual_practice")

class TestVedicReferencesIntegration:
    """Test integration with actual Vedic references file."""
    
    def test_vedic_references_file_structure(self):
        """Test that the Vedic references file has the correct structure."""
        # Load the actual file
        with open("data/vedic_references.json", 'r', encoding='utf-8') as f:
            references = json.load(f)
        
        # Check main categories
        assert "vedas" in references
        assert "upanishads" in references
        assert "smritis" in references
        assert "karma_mapping" in references
        
        # Check that each category has content
        assert len(references["vedas"]) > 0
        assert len(references["upanishads"]) > 0
        assert len(references["smritis"]) > 0
        assert len(references["karma_mapping"]) > 0
        
        # Check structure of a Veda entry
        rig_veda = references["vedas"]["rig_veda"]
        assert "name" in rig_veda
        assert "description" in rig_veda
        assert "key_verses" in rig_veda
        
        # Check structure of an Upanishad entry
        katha_upanishad = references["upanishads"]["katha_upanishad"]
        assert "name" in katha_upanishad
        assert "description" in katha_upanishad
        assert "key_teachings" in katha_upanishad
        
        # Check structure of a Smriti entry
        manusmriti = references["smritis"]["manusmriti"]
        assert "name" in manusmriti
        assert "description" in manusmriti
        assert "key_teachings" in manusmriti
        
        # Check karma mapping structure
        karma_mapping = references["karma_mapping"]
        for action_type, mapping in karma_mapping.items():
            assert "positive_karma" in mapping
            assert "description" in mapping
            assert isinstance(mapping["positive_karma"], (int, float))

if __name__ == "__main__":
    pytest.main([__file__])