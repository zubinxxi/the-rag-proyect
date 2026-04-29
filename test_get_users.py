import requests

login_data = {"username": "adonis", "password": "12345"}
response = requests.post("http://localhost:8000/auth/login", data=login_data)
print("Login:", response.status_code)
if response.status_code == 200:
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    users = requests.get("http://localhost:8000/users", headers=headers)
    print("Users status:", users.status_code)
    print("Users text:", users.text)
else:
    print(response.text)
