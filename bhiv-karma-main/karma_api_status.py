"""
Simple script to verify Karma Tracker API status and functionality.
"""

import requests
import json

def check_api_status():
    """Check if the Karma Tracker API is running and functional."""
    base_url = "http://localhost:8006"
    
    print("=" * 50)
    print("KARMA TRACKER API STATUS CHECK")
    print("=" * 50)
    
    # 1. Check health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            health_data = response.json()
            print("✓ Health Check: PASSED")
            print(f"  Service: {health_data['service']}")
            print(f"  Status: {health_data['status']}")
            print(f"  Version: {health_data['version']}")
            print(f"  Users Tracked: {health_data['users_tracked']}")
        else:
            print("✗ Health Check: FAILED")
            return False
    except Exception as e:
        print(f"✗ Health Check: FAILED - {str(e)}")
        return False
    
    # 2. Check get_karma endpoint
    try:
        response = requests.get(f"{base_url}/get_karma?user_id=test_user_001")
        if response.status_code == 200:
            karma_data = response.json()
            print("\n✓ Get Karma: PASSED")
            print(f"  User ID: {karma_data['user_id']}")
            print(f"  Karma Score: {karma_data['karma_score']}")
            print(f"  Last Update: {karma_data['last_update']}")
        else:
            print("✗ Get Karma: FAILED")
            return False
    except Exception as e:
        print(f"✗ Get Karma: FAILED - {str(e)}")
        return False
    
    # 3. Check update_karma endpoint
    try:
        update_data = {
            "user_id": "test_user_001",
            "action_type": "learning_task_completed",
            "value": 5.0
        }
        response = requests.post(f"{base_url}/update_karma", json=update_data)
        if response.status_code == 200:
            update_result = response.json()
            print("\n✓ Update Karma: PASSED")
            print(f"  New Karma Score: {update_result['karma_score']}")
            print(f"  Action: {update_result['source_action']}")
        else:
            print("✗ Update Karma: FAILED")
            return False
    except Exception as e:
        print(f"✗ Update Karma: FAILED - {str(e)}")
        return False
    
    print("\n" + "=" * 50)
    print("ALL CHECKS PASSED - API IS READY FOR USE!")
    print("=" * 50)
    return True

if __name__ == "__main__":
    check_api_status()