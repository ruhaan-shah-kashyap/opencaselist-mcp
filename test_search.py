import httpx
import getpass
import json

base = "https://api.opencaselist.com/v1"

with httpx.Client(timeout=30) as client:
    login = client.post(
        f"{base}/login",
        json={
            "username": input("Tabroom email: "),
            "password": getpass.getpass("Tabroom password: "),
            "remember": False
        }
    )

    print("Login:", login.status_code)
    login.raise_for_status()

    response = client.get(
        f"{base}/search",
        params={
            "q": "education",
            "shard": "hsld26"
        }
    )

    print("Search status:", response.status_code)

    try:
        print(json.dumps(response.json(), indent=2)[:3000])
    except ValueError:
        print(response.text[:1000])

    def find_document(obj):
        if isinstance(obj, dict):
            if obj.get("download_path"):
                return obj["download_path"]
            for value in obj.values():
                result = find_document(value)
                if result:
                    return result
        elif isinstance(obj, list):
            for value in obj:
                result = find_document(value)
                if result:
                    return result
        return None

    path = find_document(response.json())

    if path:
        download = client.get(
            f"{base}/download",
            params={"path": path}
        )

        print("Download status:", download.status_code)
        print("Content type:", download.headers.get("content-type"))
        print("Response size:", len(download.content))
    else:
        print("No downloadable document found.")

    def find_document(obj):
        if isinstance(obj, dict):
            if obj.get("download_path"):
                return obj["download_path"]
            for value in obj.values():
                result = find_document(value)
                if result:
                    return result
        elif isinstance(obj, list):
            for value in obj:
                result = find_document(value)
                if result:
                    return result
        return None

    path = find_document(response.json())

    if path:
        download = client.get(
            f"{base}/download",
            params={"path": path}
        )

        print("Download status:", download.status_code)
        print("Content type:", download.headers.get("content-type"))
        print("Response size:", len(download.content))
    else:
        print("No downloadable document found.")
