import requests
import json
import time

API_URL = "http://localhost:5000/api"

def wait_for_api():
    print("⏳ Waiting for API to be ready...")
    for i in range(30): # Wait up to 5 minutes
        try:
            # Check Swagger UI or Health endpoint if it existed
            # We'll just check if connection is refused
            requests.get(f"{API_URL}/Auth/login", timeout=2) # 405 Method Not Allowed is fine, means server is up
            print("🚀 API is reachable!")
            return True
        except requests.exceptions.ConnectionError:
            time.sleep(10)
            print(f"   ... still waiting ({i*10}s)")
    return False

def seed():
    if not wait_for_api():
        print("❌ Timed out waiting for API. Is Docker running?")
        return

    print("🌱 Seeding database...")
    
    # 1. Register User
    try:
        print("Creating user: admin@test.com...")
        resp = requests.post(f"{API_URL}/Auth/register", json={
            "email": "admin@test.com",
            "password": "password123"
        })
        if resp.status_code == 200:
            token = resp.json()["token"]
            print("✅ User created. Token acquired.")
        else:
            print(f"⚠️ User creation failed (might exist): {resp.text}")
            # Try login
            resp = requests.post(f"{API_URL}/Auth/login", json={
                "email": "admin@test.com",
                "password": "password123"
            })
            if resp.status_code == 200:
                token = resp.json()["token"]
                print("✅ Logged in.")
            else:
                print("❌ Login failed. Exiting.")
                return

        # 2. Upload Dummy Document
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create dummy file
        with open("sample_policy.txt", "w") as f:
            f.write("This is a sample verification policy. The reimbursement limit is $500.")
            
        print("Uploading document...")
        with open("sample_policy.txt", "rb") as f:
            files = {"file": ("sample_policy.txt", f, "text/plain")}
            resp = requests.post(f"{API_URL}/Documents", headers=headers, files=files)
            
        if resp.status_code == 200:
            doc_id = resp.json()["id"]
            print(f"✅ Document uploaded: {doc_id}")
        else:
            print(f"❌ Upload failed: {resp.text}")

        print("✨ Seeding complete. You can now use the Manual Testing Guide.")

    except Exception as e:
        print(f"❌ Error connecting to API: {e}")
        print("Make sure docker-compose is running!")

if __name__ == "__main__":
    seed()
