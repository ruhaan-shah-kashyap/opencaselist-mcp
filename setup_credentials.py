import keyring
import getpass
import httpx

service = "OpenCaselist-Private-MCP"

username = input("Tabroom email: ")
password = getpass.getpass("Tabroom password: ")

with httpx.Client(timeout=30) as client:
    response = client.post(
        "https://api.opencaselist.com/v1/login",
        json={
            "username": username,
            "password": password,
            "remember": False
        }
    )

    response.raise_for_status()

    if "caselist_token" not in client.cookies:
        raise RuntimeError("Session cookie missing")

keyring.set_password(service, "username", username)
keyring.set_password(service, "password", password)

del password

print("Authentication verified.")
print("Credentials saved securely in macOS Keychain.")
