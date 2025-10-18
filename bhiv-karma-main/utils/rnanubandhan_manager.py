"""
Rnanubandhan Manager - Handles karmic debt relationships and resolution.
"""

import json
import os
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import get_logger
from utils.vedic_karma_mapper import get_relevant_scriptures

# Get the directory of this file to build absolute paths
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(CURRENT_DIR), 'data')

logger = get_logger(__name__)

class RnanubandhanManager:
    """Manages karmic debt relationships and resolution."""
    
    def __init__(self, schema_file: Optional[str] = None):
        """
        Initialize the Rnanubandhan Manager.
        
        Args:
            schema_file: Path to the Rnanubandhan schema JSON file
        """
        if schema_file is None:
            schema_file = os.path.join(DATA_DIR, "rnanubandhan_schema.json")
        self.schema_file = schema_file
        self.schema = self._load_schema()
        self.debt_storage = {}  # In-memory storage (would be MongoDB in production)
        logger.info("Rnanubandhan Manager initialized successfully")
    
    def _load_schema(self) -> Dict[str, Any]:
        """
        Load Rnanubandhan schema from JSON file.
        
        Returns:
            Dictionary containing Rnanubandhan schema
        """
        try:
            if os.path.exists(self.schema_file):
                with open(self.schema_file, 'r', encoding='utf-8') as f:
                    schema = json.load(f)
                logger.info(f"Loaded Rnanubandhan schema from {self.schema_file}")
                return schema
            else:
                logger.warning(f"Rnanubandhan schema file not found: {self.schema_file}")
                return self._get_default_schema()
        except Exception as e:
            logger.error(f"Error loading Rnanubandhan schema: {e}")
            return self._get_default_schema()
    
    def _get_default_schema(self) -> Dict[str, Any]:
        """
        Get default Rnanubandhan schema if file loading fails.
        
        Returns:
            Default Rnanubandhan schema dictionary
        """
        return {
            "rnanubandhan": {
                "debt_types": {
                    "karmic_debt": {
                        "description": "Debt arising from negative actions",
                        "karma_impact": "negative"
                    }
                },
                "resolution_methods": {
                    "karma_repayment": {
                        "description": "Repaying through positive actions",
                        "karma_multiplier": 1.2
                    }
                }
            }
        }
    
    def create_debt_record(
        self,
        source_user: str,
        target_user: str,
        debt_type: str,
        karma_balance: float,
        description: str = "",
        source_action: str = ""
    ) -> Dict[str, Any]:
        """
        Create a new karmic debt record.
        
        Args:
            source_user: User who owes the debt (debtor)
            target_user: User to whom the debt is owed (creditor)
            debt_type: Type of debt
            karma_balance: Amount of karma debt (negative) or credit (positive)
            description: Description of the debt
            source_action: Action that created the debt
            
        Returns:
            Dictionary containing the created debt record
        """
        # Validate debt type
        if debt_type not in self.schema["rnanubandhan"]["debt_types"]:
            logger.warning(f"Unknown debt type: {debt_type}")
        
        # Get relevant scripture references
        scriptures = get_relevant_scriptures(source_action or debt_type)
        scripture_reference = {}
        if scriptures["scripture_references"]:
            # Take the first reference
            ref = scriptures["scripture_references"][0]
            scripture_reference = {
                "text": ref.get("text", ""),
                "verse": ref.get("verse", ""),
                "translation": ref.get("translation", "")
            }
        
        # Create debt record
        debt_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        debt_record = {
            "_id": debt_id,
            "source_user": source_user,
            "target_user": target_user,
            "debt_type": debt_type,
            "karma_balance": karma_balance,
            "description": description,
            "source_action": source_action,
            "scripture_reference": scripture_reference,
            "status": "active",
            "created_at": timestamp,
            "updated_at": timestamp
        }
        
        # Store in memory (would be in MongoDB in production)
        self.debt_storage[debt_id] = debt_record
        
        logger.info(f"Created debt record {debt_id}: {source_user} owes {target_user} {karma_balance} karma")
        return debt_record
    
    def get_user_debts(self, user_id: str) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all debt records for a user (both as debtor and creditor).
        
        Args:
            user_id: User ID to get debts for
            
        Returns:
            Dictionary with debts_owed and debts_due lists
        """
        debts_owed = []
        debts_due = []
        
        for debt_id, debt_record in self.debt_storage.items():
            if debt_record["source_user"] == user_id:
                debts_owed.append(debt_record)
            elif debt_record["target_user"] == user_id:
                debts_due.append(debt_record)
        
        return {
            "debts_owed": debts_owed,
            "debts_due": debts_due
        }
    
    def get_debt_by_id(self, debt_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific debt record by ID.
        
        Args:
            debt_id: ID of the debt record
            
        Returns:
            Debt record or None if not found
        """
        return self.debt_storage.get(debt_id)
    
    def resolve_debt(
        self,
        debt_id: str,
        resolution_method: str,
        resolver_user: str = ""
    ) -> Dict[str, Any]:
        """
        Resolve a karmic debt.
        
        Args:
            debt_id: ID of the debt to resolve
            resolution_method: Method used to resolve the debt
            resolver_user: User resolving the debt (if different from creditor)
            
        Returns:
            Dictionary with resolution status and updated debt record
        """
        # Check if debt exists
        if debt_id not in self.debt_storage:
            return {
                "status": "error",
                "message": f"Debt record {debt_id} not found"
            }
        
        debt_record = self.debt_storage[debt_id]
        
        # Validate resolution method
        if resolution_method not in self.schema["rnanubandhan"]["resolution_methods"]:
            logger.warning(f"Unknown resolution method: {resolution_method}")
        
        # Update debt record
        debt_record["status"] = "resolved"
        debt_record["resolved_at"] = datetime.now().isoformat()
        debt_record["resolution_method"] = resolution_method
        debt_record["updated_at"] = datetime.now().isoformat()
        
        # If resolver is specified and different from target user, note it
        if resolver_user and resolver_user != debt_record["target_user"]:
            debt_record["resolver_user"] = resolver_user
        
        logger.info(f"Resolved debt {debt_id} using method: {resolution_method}")
        return {
            "status": "success",
            "message": f"Debt {debt_id} resolved successfully",
            "debt_record": debt_record
        }
    
    def transfer_debt(
        self,
        debt_id: str,
        new_target_user: str
    ) -> Dict[str, Any]:
        """
        Transfer a debt to a new creditor.
        
        Args:
            debt_id: ID of the debt to transfer
            new_target_user: New user to whom the debt is owed
            
        Returns:
            Dictionary with transfer status and updated debt record
        """
        # Check if debt exists
        if debt_id not in self.debt_storage:
            return {
                "status": "error",
                "message": f"Debt record {debt_id} not found"
            }
        
        debt_record = self.debt_storage[debt_id]
        
        # Can only transfer active debts
        if debt_record["status"] != "active":
            return {
                "status": "error",
                "message": f"Cannot transfer debt {debt_id} with status: {debt_record['status']}"
            }
        
        # Update debt record
        old_target_user = debt_record["target_user"]
        debt_record["target_user"] = new_target_user
        debt_record["updated_at"] = datetime.now().isoformat()
        
        logger.info(f"Transferred debt {debt_id} from {old_target_user} to {new_target_user}")
        return {
            "status": "success",
            "message": f"Debt {debt_id} transferred successfully",
            "debt_record": debt_record
        }
    
    def get_debt_summary(self, user_id: str) -> Dict[str, Any]:
        """
        Get a summary of a user's karmic debt situation.
        
        Args:
            user_id: User ID to get summary for
            
        Returns:
            Dictionary with debt summary information
        """
        user_debts = self.get_user_debts(user_id)
        
        # Calculate totals
        total_owed = sum(debt["karma_balance"] for debt in user_debts["debts_owed"] if debt["status"] == "active")
        total_due = sum(debt["karma_balance"] for debt in user_debts["debts_due"] if debt["status"] == "active")
        net_karma = total_due + total_owed  # Owed is negative, due is positive
        
        # Count active debts
        active_owed = len([debt for debt in user_debts["debts_owed"] if debt["status"] == "active"])
        active_due = len([debt for debt in user_debts["debts_due"] if debt["status"] == "active"])
        
        return {
            "user_id": user_id,
            "total_karma_owed": abs(total_owed),
            "total_karma_due": total_due,
            "net_karma_balance": net_karma,
            "active_debts_owed": active_owed,
            "active_debts_due": active_due,
            "karmic_status": self._determine_karmic_status(net_karma)
        }
    
    def _determine_karmic_status(self, net_karma: float) -> str:
        """
        Determine karmic status based on net karma balance.
        
        Args:
            net_karma: Net karma balance
            
        Returns:
            Karmic status description
        """
        if net_karma > 10:
            return "karmically_blessed"
        elif net_karma > 0:
            return "karmically_positive"
        elif net_karma == 0:
            return "karmically_balanced"
        elif net_karma > -10:
            return "karmically_burdened"
        else:
            return "karmically_heavily_burdened"
    
    def adjust_karma_balance(self, user_id: str, adjustment: float) -> Dict[str, Any]:
        """
        Adjust a user's karma balance based on debt resolution.
        
        Args:
            user_id: User ID to adjust karma for
            adjustment: Karma adjustment amount
            
        Returns:
            Dictionary with adjustment status
        """
        # This would typically integrate with the main karma system
        # For now, we'll just log the adjustment
        logger.info(f"Adjusted karma for user {user_id} by {adjustment}")
        
        return {
            "status": "success",
            "message": f"Karma adjusted by {adjustment} for user {user_id}",
            "new_balance": adjustment  # Placeholder
        }

# Global instance
rnanubandhan_manager = RnanubandhanManager()

def create_karmic_debt(
    source_user: str,
    target_user: str,
    debt_type: str,
    karma_balance: float,
    description: str = "",
    source_action: str = ""
) -> Dict[str, Any]:
    """
    Create a new karmic debt record.
    
    Args:
        source_user: User who owes the debt (debtor)
        target_user: User to whom the debt is owed (creditor)
        debt_type: Type of debt
        karma_balance: Amount of karma debt (negative) or credit (positive)
        description: Description of the debt
        source_action: Action that created the debt
        
    Returns:
        Dictionary containing the created debt record
    """
    return rnanubandhan_manager.create_debt_record(
        source_user, target_user, debt_type, karma_balance, description, source_action
    )

def get_user_karmic_debts(user_id: str) -> Dict[str, List[Dict[str, Any]]]:
    """
    Get all karmic debt records for a user.
    
    Args:
        user_id: User ID to get debts for
        
    Returns:
        Dictionary with debts_owed and debts_due lists
    """
    return rnanubandhan_manager.get_user_debts(user_id)

def resolve_karmic_debt(
    debt_id: str,
    resolution_method: str,
    resolver_user: str = ""
) -> Dict[str, Any]:
    """
    Resolve a karmic debt.
    
    Args:
        debt_id: ID of the debt to resolve
        resolution_method: Method used to resolve the debt
        resolver_user: User resolving the debt (if different from creditor)
        
    Returns:
        Dictionary with resolution status and updated debt record
    """
    return rnanubandhan_manager.resolve_debt(debt_id, resolution_method, resolver_user)

def transfer_karmic_debt(
    debt_id: str,
    new_target_user: str
) -> Dict[str, Any]:
    """
    Transfer a karmic debt to a new creditor.
    
    Args:
        debt_id: ID of the debt to transfer
        new_target_user: New user to whom the debt is owed
        
    Returns:
        Dictionary with transfer status and updated debt record
    """
    return rnanubandhan_manager.transfer_debt(debt_id, new_target_user)

def get_karmic_debt_summary(user_id: str) -> Dict[str, Any]:
    """
    Get a summary of a user's karmic debt situation.
    
    Args:
        user_id: User ID to get summary for
        
    Returns:
        Dictionary with debt summary information
    """
    return rnanubandhan_manager.get_debt_summary(user_id)

if __name__ == "__main__":
    # Example usage
    manager = RnanubandhanManager()
    
    print("Rnanubandhan Manager Test")
    print("=" * 40)
    
    # Create a test debt
    debt = manager.create_debt_record(
        source_user="user1",
        target_user="user2",
        debt_type="karmic_debt",
        karma_balance=-15.0,
        description="Harm caused through negative speech",
        source_action="harsh_words"
    )
    
    print(f"Created debt: {debt['_id']}")
    print(f"Debt details: {debt}")
    
    # Get user debts
    user_debts = manager.get_user_debts("user1")
    print(f"User1 debts: {len(user_debts['debts_owed'])} owed, {len(user_debts['debts_due'])} due")
    
    # Get debt summary
    summary = manager.get_debt_summary("user1")
    print(f"User1 summary: {summary}")
    
    # Resolve debt
    resolution = manager.resolve_debt(debt["_id"], "karma_repayment")
    print(f"Resolution: {resolution['status']}")