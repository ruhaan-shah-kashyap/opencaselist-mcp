import httpx
import getpass

base = "https://api.opencaselist.com/v1"

username = input("Tabroom email: ")
password = getpass.getpass("Tabroom password: ")

with httpx.Client(timeout=30, follow_redirects=False) as client:
    response = client.post(
        f"{base}/login",
        json={
            "username": username,
            "password": password,
            "remember": False
        }
    )

    del password

    print("Login status:", response.status_code)
    print("Session cookie received:",
          "caselist_token" in client.cookies)

    if response.status_code not in (200, 201):
        print("Authentication failed.")
        raise SystemExit(1)

    response = client.get(f"{base}/caselists")
    print("Caselist request status:", response.status_code)

    if response.status_code == 200:
        for item in response.json():
            print(
                item.get("slug"),
                item.get("name"),
                item.get("year")
            )
