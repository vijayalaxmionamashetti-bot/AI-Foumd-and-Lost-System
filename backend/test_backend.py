import asyncio
import sys
import json
from fastapi.testclient import TestClient
from app.main import app

def run_tests():
    print("=== Starting API Acceptance Verification Tests ===")
    client = TestClient(app)
    
    # 1. Health Check Test
    print("\n[Test 1] GET /health")
    res = client.get("/health")
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 2. Register Test User
    print("\n[Test 2] POST /api/auth/register")
    import time
    test_user_email = f"test_vijay_{int(time.time()*1000)}@example.com"
    reg_payload = {
        "name": "Test Vijay",
        "email": test_user_email,
        "password": "mysecretpassword"
    }
    res = client.post("/api/auth/register", json=reg_payload)
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 201, f"Expected 201, got {res.status_code}"
    user_data = res.json()["user"]
    user_id = user_data["id"]
    
    # Duplicate email registration test
    print("\n[Test 2.1] Duplicate Register Conflict Test")
    res_dup = client.post("/api/auth/register", json=reg_payload)
    print(f"Status: {res_dup.status_code}, Response: {res_dup.json()}")
    assert res_dup.status_code == 409, f"Expected 409, got {res_dup.status_code}"
    
    # 3. Login Test
    print("\n[Test 3] POST /api/auth/login")
    login_payload = {
        "email": test_user_email,
        "password": "mysecretpassword"
    }
    res = client.post("/api/auth/login", json=login_payload)
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 4. Create Lost Item
    print("\n[Test 4] POST /api/items (Lost Item)")
    lost_item_payload = {
        "user_id": user_id,
        "type": "lost",
        "item_name": "Black HP Laptop Bag",
        "description": "Black laptop bag containing an HP charger and notebooks",
        "location": "College Library",
        "date": "2026-08-10",
        "category": "electronics",
        "color": "black",
        "brand": "HP"
    }
    res = client.post("/api/items", json=lost_item_payload)
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 201, f"Expected 201, got {res.status_code}"
    lost_item_id = res.json()["id"]
    
    # 5. Create Found Item
    print("\n[Test 5] POST /api/items (Found Item)")
    found_item_payload = {
        "user_id": user_id,
        "type": "found",
        "item_name": "Black Backpack",
        "description": "Found a black backpack near library reading room with HP charger inside",
        "location": "College Library",
        "date": "2026-08-10",
        "category": "electronics",
        "color": "black",
        "brand": "HP"
    }
    res = client.post("/api/items", json=found_item_payload)
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 201, f"Expected 201, got {res.status_code}"
    found_item_id = res.json()["id"]
    
    # 6. List Items
    print("\n[Test 6] GET /api/items?type=lost")
    res = client.get("/api/items?type=lost")
    print(f"Status: {res.status_code}, Count: {len(res.json())}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 7. Update Item
    print("\n[Test 7] PUT /api/items/{id}")
    res = client.put(f"/api/items/{lost_item_id}", json={"brand": "HP Hewlett Packard"})
    print(f"Status: {res.status_code}, Updated Brand: {res.json().get('brand')}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 8. AI Categorize Test
    print("\n[Test 8] POST /api/ai/categorize")
    cat_payload = {
        "item_name": "Black Samsung phone",
        "description": "Black Samsung mobile phone found near cafeteria"
    }
    res = client.post("/api/ai/categorize", json=cat_payload)
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 9. AI Improve Description Test
    print("\n[Test 9] POST /api/ai/improve-description")
    desc_payload = {
        "item_name": "black bag",
        "description": "bag found near library"
    }
    res = client.post("/api/ai/improve-description", json=desc_payload)
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 10. AI Match Test
    print("\n[Test 10] POST /api/ai/match")
    match_payload = {
        "lost_item_id": lost_item_id,
        "found_item_id": found_item_id
    }
    res = client.post("/api/ai/match", json=match_payload)
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 11. Item Matches Search Test
    print("\n[Test 11] GET /api/items/{id}/matches")
    res = client.get(f"/api/items/{lost_item_id}/matches")
    print(f"Status: {res.status_code}, Matches count: {len(res.json().get('matches', []))}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 12. Dashboard Stats Test
    print("\n[Test 12] GET /api/dashboard/stats")
    res = client.get("/api/dashboard/stats")
    print(f"Status: {res.status_code}, Stats: {res.json()}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 13. Delete Item Test
    print("\n[Test 13] DELETE /api/items/{id}")
    res = client.delete(f"/api/items/{found_item_id}")
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    
    # 14. Delete User Test
    print("\n[Test 14] DELETE /api/users/{id}")
    res = client.delete(f"/api/users/{user_id}")
    print(f"Status: {res.status_code}, Response: {res.json()}")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"

    print("\n==================================================")
    print(" ALL 14 BACKEND ACCEPTANCE TESTS PASSED SUCCESSFULLY! ")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
