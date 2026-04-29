from fastapi.testclient import TestClient
import sys
sys.path.append("./backend")
from main import app

client = TestClient(app)

# Login to get token
login_data = {"username": "adonis", "password": "12345"}
response = client.post("/auth/login", data=login_data)
token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Get users
users = client.get("/users", headers=headers).json()
u1 = [u for u in users if u["username"] == "user_1"][0]

# Update with same data
data = {
    "username": "user_1",
    "role": "user",
    "first_name": "Test",
    "last_name": "User",
    "email": "user1@example.com"
}

resp = client.put(f"/users/{u1['id']}", json=data, headers=headers)
print("Same data:", resp.json())

# Update with duplicate email
data["email"] = "adonis@example.com"
resp2 = client.put(f"/users/{u1['id']}", json=data, headers=headers)
print("Duplicate email:", resp2.json())

# Update with duplicate username
data["email"] = "user1@example.com"
data["username"] = "adonis"
resp3 = client.put(f"/users/{u1['id']}", json=data, headers=headers)
print("Duplicate username:", resp3.json())

