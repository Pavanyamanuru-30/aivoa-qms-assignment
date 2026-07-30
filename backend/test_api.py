import requests
import json

BASE_URL = "http://localhost:8001"

def test_flow():
    # 1. Register
    req = requests.post(f"{BASE_URL}/register", json={
        "Email": "testbug3@example.com",
        "Name": "Bug Tester",
        "Password": "password123",
        "Role": "Complaint Officer"
    })
    print("Register Status:", req.status_code)
    print("Register Response:", req.text)

    # 2. Login
    login_req = requests.post(f"{BASE_URL}/token", data={
        "username": "testbug@example.com",
        "password": "password123"
    })
    
    if login_req.status_code != 200:
        print("Login failed:", login_req.text)
        return
        
    token = login_req.json().get("access_token")
    
    # 3. Create complaint
    headers = {"Authorization": f"Bearer {token}"}
    complaint_data = {"Description": "Test complaint regarding broken tablets in batch B123"}
    
    print("Creating complaint...")
    create_req = requests.post(f"{BASE_URL}/complaints", json=complaint_data, headers=headers)
    print("Status Code:", create_req.status_code)
    print("Response:", create_req.text)

if __name__ == "__main__":
    test_flow()
