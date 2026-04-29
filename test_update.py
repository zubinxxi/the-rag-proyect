import requests

data = {
    "username": "user_1",
    "role": "user",
    "first_name": "Test",
    "last_name": "User",
    "email": "user1@example.com"
}
# We need auth first
login = requests.post("http://localhost:8000/auth/login", data={"username": "adonis", "password": "12345"})
token = login.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Get users
users = requests.get("http://localhost:8000/users", headers=headers).json()
u1 = [u for u in users if u["username"] == "user_1"][0]

# Update
resp = requests.put(f"http://localhost:8000/users/{u1['id']}", json=data, headers=headers)
print(resp.json())
