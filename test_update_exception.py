import requests

data = {
    "username": "adonis",
    "role": "superadmin",
    "first_name": "Adonis",
    "last_name": "Admin",
    "email": "adonis@example.com"
}
# We need auth first
login = requests.post("http://localhost:8000/auth/login", data={"username": "adonis", "password": "12345"})
token = login.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Get users
users = requests.get("http://localhost:8000/users", headers=headers).json()
u1 = [u for u in users if u["username"] == "adonis"][0]

# Update
resp = requests.put(f"http://localhost:8000/users/{u1['id']}", json=data, headers=headers)
print(resp.json())
