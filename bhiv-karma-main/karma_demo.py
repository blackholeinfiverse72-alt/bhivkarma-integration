"""
Karma Tracker Demo Script

This script demonstrates the 3 test actions for validating the Karma Tracker integration.
"""

import requests
import time
import json

def demo_karma_tracker():
    """Demonstrate the 3 test actions for Karma Tracker validation."""
    
    base_url = "http://localhost:8006"
    user_id = "demo_user_001"
    
    print("=" * 60)
    print("KARMA TRACKER DEMO")
    print("=" * 60)
    print(f"Base URL: {base_url}")
    print(f"User ID: {user_id}")
    print("=" * 60)
    
    # Test 1: Initial karma check
    print("\n1. Checking initial karma...")
    try:
        response = requests.get(f"{base_url}/get_karma", params={"user_id": user_id})
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test 2: Simulate learning task completion (+10 karma)
    print("\n2. Simulating learning task completion...")
    try:
        payload = {
            "user_id": user_id,
            "action_type": "learning_task_completed",
            "value": 10.0
        }
        response = requests.post(f"{base_url}/update_karma", json=payload)
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    
    time.sleep(1)  # Small delay
    
    # Test 3: Simulate agent suggestion (+5 karma)
    print("\n3. Simulating agent suggestion...")
    try:
        payload = {
            "user_id": user_id,
            "action_type": "suggestion_provided",
            "value": 5.0
        }
        response = requests.post(f"{base_url}/update_karma", json=payload)
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    
    time.sleep(1)  # Small delay
    
    # Test 4: Simulate skipped task (-2 karma)
    print("\n4. Simulating skipped task (negative karma)...")
    try:
        payload = {
            "user_id": user_id,
            "action_type": "task_skipped",
            "value": -2.0
        }
        response = requests.post(f"{base_url}/update_karma", json=payload)
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Final check
    print("\n5. Final karma check...")
    try:
        response = requests.get(f"{base_url}/get_karma", params={"user_id": user_id})
        print(f"   Status Code: {response.status_code}")
        final_karma = response.json()
        print(f"   Response: {final_karma}")
        
        # Validate final score
        expected_score = 10.0 + 5.0 - 2.0  # 13.0
        if abs(final_karma["karma_score"] - expected_score) < 0.001:
            print(f"   ✅ Validation successful! Expected: {expected_score}, Got: {final_karma['karma_score']}")
        else:
            print(f"   ❌ Validation failed! Expected: {expected_score}, Got: {final_karma['karma_score']}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Check events
    print("\n6. Checking event log...")
    try:
        with open("logs/karma_events.log", "r") as f:
            lines = f.readlines()
            print(f"   Found {len(lines)} events in log")
            if lines:
                # Show last few events
                for line in lines[-3:]:
                    event = json.loads(line.strip())
                    print(f"   - {event['payload']['source_action']}: {event['payload']['karma_score']}")
    except Exception as e:
        print(f"   Error reading event log: {e}")
    
    print("\n" + "=" * 60)
    print("DEMO COMPLETED")
    print("=" * 60)

if __name__ == "__main__":
    demo_karma_tracker()