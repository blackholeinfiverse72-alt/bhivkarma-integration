"""
Vedic Karma Mapper - Maps actions to Vedic references and calculates karma based on scriptural principles.
"""

import json
import os
from typing import Dict, List, Any, Optional
from utils.logger import get_logger

logger = get_logger(__name__)

class VedicKarmaMapper:
    """Maps actions to Vedic references and calculates karma based on scriptural principles."""
    
    def __init__(self, references_file: str = "data/vedic_references.json"):
        """
        Initialize the Vedic Karma Mapper.
        
        Args:
            references_file: Path to the Vedic references JSON file
        """
        self.references_file = references_file
        self.vedic_references = self._load_references()
        logger.info("Vedic Karma Mapper initialized successfully")
    
    def _load_references(self) -> Dict[str, Any]:
        """
        Load Vedic references from JSON file.
        
        Returns:
            Dictionary containing Vedic references
        """
        try:
            if os.path.exists(self.references_file):
                with open(self.references_file, 'r', encoding='utf-8') as f:
                    references = json.load(f)
                logger.info(f"Loaded Vedic references from {self.references_file}")
                return references
            else:
                logger.warning(f"Vedic references file not found: {self.references_file}")
                return self._get_default_references()
        except Exception as e:
            logger.error(f"Error loading Vedic references: {e}")
            return self._get_default_references()
    
    def _get_default_references(self) -> Dict[str, Any]:
        """
        Get default Vedic references if file loading fails.
        
        Returns:
            Default Vedic references dictionary
        """
        return {
            "karma_mapping": {
                "learning_task_completed": {
                    "positive_karma": 10,
                    "description": "Completing educational or learning tasks"
                },
                "suggestion_provided": {
                    "positive_karma": 5,
                    "description": "Providing helpful suggestions or guidance"
                },
                "agent_suggestion_provided": {
                    "positive_karma": 5,
                    "description": "Agent providing beneficial suggestions"
                },
                "voice_interaction": {
                    "positive_karma": 3,
                    "description": "Engaging in voice-based interaction"
                },
                "task_skipped": {
                    "positive_karma": -2,
                    "description": "Skipping assigned tasks"
                }
            }
        }
    
    def get_karma_value_for_action(self, action_type: str) -> float:
        """
        Get the karma value for a specific action type based on Vedic principles.
        
        Args:
            action_type: Type of action performed
            
        Returns:
            Karma value for the action
        """
        # First check if it's a standard action type
        if "karma_mapping" in self.vedic_references:
            karma_mapping = self.vedic_references["karma_mapping"]
            if action_type in karma_mapping:
                return float(karma_mapping[action_type]["positive_karma"])
        
        # Default values for standard actions
        default_values = {
            "learning_task_completed": 10.0,
            "suggestion_provided": 5.0,
            "agent_suggestion_provided": 5.0,
            "voice_interaction": 3.0,
            "task_skipped": -2.0
        }
        
        return default_values.get(action_type, 0.0)
    
    def get_scripture_references_for_action(self, action_type: str) -> List[Dict[str, Any]]:
        """
        Get relevant Vedic scripture references for an action type.
        
        Args:
            action_type: Type of action performed
            
        Returns:
            List of scripture references related to the action
        """
        references = []
        
        # Search through all Vedic texts for relevant references
        for category in ["vedas", "upanishads", "smritis", "brahmanas", "aranyakas"]:
            if category in self.vedic_references:
                for text_name, text_data in self.vedic_references[category].items():
                    if "key_teachings" in text_data:
                        for teaching in text_data["key_teachings"]:
                            if "karma_types" in teaching and action_type in teaching["karma_types"]:
                                references.append({
                                    "text": text_data.get("name", text_name),
                                    "verse": teaching.get("verse", ""),
                                    "text_content": teaching.get("text", ""),
                                    "translation": teaching.get("translation", ""),
                                    "karma_context": teaching.get("karma_context", "")
                                })
                    elif "key_verses" in text_data:
                        for verse in text_data["key_verses"]:
                            if "karma_types" in verse and action_type in verse["karma_types"]:
                                references.append({
                                    "text": text_data.get("name", text_name),
                                    "verse": verse.get("verse_id", ""),
                                    "text_content": verse.get("text", ""),
                                    "translation": verse.get("translation", ""),
                                    "karma_context": verse.get("karma_context", "")
                                })
        
        return references
    
    def get_karma_context_description(self, action_type: str) -> str:
        """
        Get a description of the karma context for an action type.
        
        Args:
            action_type: Type of action performed
            
        Returns:
            Description of the karma context
        """
        if "karma_mapping" in self.vedic_references:
            karma_mapping = self.vedic_references["karma_mapping"]
            if action_type in karma_mapping:
                return karma_mapping[action_type].get("description", f"Action type: {action_type}")
        
        return f"Action type: {action_type}"
    
    def get_all_action_types(self) -> List[str]:
        """
        Get all available action types from Vedic references and standard actions.
        
        Returns:
            List of all action types
        """
        action_types = set()
        
        # Collect action types from karma mapping
        if "karma_mapping" in self.vedic_references:
            action_types.update(self.vedic_references["karma_mapping"].keys())
        
        # Collect action types from scripture references
        for category in ["vedas", "upanishads", "smritis", "brahmanas", "aranyakas"]:
            if category in self.vedic_references:
                for text_name, text_data in self.vedic_references[category].items():
                    if "key_teachings" in text_data:
                        for teaching in text_data["key_teachings"]:
                            if "karma_types" in teaching:
                                action_types.update(teaching["karma_types"])
                    elif "key_verses" in text_data:
                        for verse in text_data["key_verses"]:
                            if "karma_types" in verse:
                                action_types.update(verse["karma_types"])
        
        # Add standard action types that should always be available
        standard_actions = [
            "learning_task_completed",
            "suggestion_provided", 
            "task_skipped",
            "voice_interaction",
            "agent_suggestion_provided"
        ]
        action_types.update(standard_actions)
        
        return list(action_types)
    
    def get_relevant_scriptures(self, action_type: str) -> Dict[str, Any]:
        """
        Get comprehensive information about relevant scriptures for an action.
        
        Args:
            action_type: Type of action performed
            
        Returns:
            Dictionary with scripture information
        """
        scriptures = {
            "action_type": action_type,
            "karma_value": self.get_karma_value_for_action(action_type),
            "karma_context": self.get_karma_context_description(action_type),
            "scripture_references": self.get_scripture_references_for_action(action_type)
        }
        
        return scriptures

# Global instance
vedic_karma_mapper = VedicKarmaMapper()

def get_karma_value_for_action(action_type: str) -> float:
    """
    Get the karma value for a specific action type.
    
    Args:
        action_type: Type of action performed
        
    Returns:
        Karma value for the action
    """
    return vedic_karma_mapper.get_karma_value_for_action(action_type)

def get_scripture_references_for_action(action_type: str) -> List[Dict[str, Any]]:
    """
    Get relevant Vedic scripture references for an action type.
    
    Args:
        action_type: Type of action performed
        
    Returns:
        List of scripture references related to the action
    """
    return vedic_karma_mapper.get_scripture_references_for_action(action_type)

def get_karma_context_description(action_type: str) -> str:
    """
    Get a description of the karma context for an action type.
    
    Args:
        action_type: Type of action performed
        
    Returns:
        Description of the karma context
    """
    return vedic_karma_mapper.get_karma_context_description(action_type)

def get_relevant_scriptures(action_type: str) -> Dict[str, Any]:
    """
    Get comprehensive information about relevant scriptures for an action.
    
    Args:
        action_type: Type of action performed
        
    Returns:
        Dictionary with scripture information
    """
    return vedic_karma_mapper.get_relevant_scriptures(action_type)

if __name__ == "__main__":
    # Example usage
    mapper = VedicKarmaMapper()
    
    print("Vedic Karma Mapper Test")
    print("=" * 40)
    
    # Test action types
    test_actions = ["learning_task_completed", "suggestion_provided", "spiritual_practice"]
    
    for action in test_actions:
        print(f"\nAction: {action}")
        print(f"Karma Value: {mapper.get_karma_value_for_action(action)}")
        print(f"Context: {mapper.get_karma_context_description(action)}")
        
        references = mapper.get_scripture_references_for_action(action)
        if references:
            print("Scripture References:")
            for ref in references[:2]:  # Show first 2 references
                print(f"  - {ref['text']} {ref['verse']}: {ref['translation']}")
        else:
            print("No specific scripture references found")