import io
import httpx
import keyring
from urllib.parse import quote
from docx import Document
from mcp.server.fastmcp import FastMCP

BASE = "https://api.opencaselist.com/v1"
SERVICE = "OpenCaselist-Private-MCP"

mcp = FastMCP("OpenCaselist")
client = httpx.Client(timeout=60, follow_redirects=False)


def authenticate():
    username = keyring.get_password(SERVICE, "username")
    password = keyring.get_password(SERVICE, "password")

    if not username or not password:
        raise RuntimeError("Run setup_credentials.py first.")

    response = client.post(
        f"{BASE}/login",
        json={
            "username": username,
            "password": password,
            "remember": False
        }
    )
    response.raise_for_status()

    if "caselist_token" not in client.cookies:
        raise RuntimeError("Authentication cookie missing.")


def request(endpoint, params=None):
    if "caselist_token" not in client.cookies:
        authenticate()

    response = client.get(
        f"{BASE}/{endpoint}",
        params=params
    )

    if response.status_code == 401:
        authenticate()
        response = client.get(
            f"{BASE}/{endpoint}",
            params=params
        )

    response.raise_for_status()
    return response


def segment(value):
    return quote(value, safe="")


def team_endpoint(caselist, school, team):
    return (
        f"caselists/{segment(caselist)}"
        f"/schools/{segment(school)}"
        f"/teams/{segment(team)}"
    )


@mcp.tool()
def list_caselists() -> dict:
    """List available debate caselists."""
    return {"caselists": request("caselists").json()}


@mcp.tool()
def search_evidence(
    query: str,
    caselist: str = "hsld26"
) -> dict:
    """Search debate disclosures and evidence."""
    return {
        "results": request(
            "search",
            {"q": query, "shard": caselist}
        ).json()
    }


@mcp.tool()
def list_schools(caselist: str = "hsld26") -> dict:
    """List schools in a debate caselist."""
    return {
        "schools": request(
            f"caselists/{segment(caselist)}/schools"
        ).json()
    }


@mcp.tool()
def list_teams(
    school: str,
    caselist: str = "hsld26"
) -> dict:
    """List debate teams at a school."""
    return {
        "teams": request(
            f"caselists/{segment(caselist)}"
            f"/schools/{segment(school)}/teams"
        ).json()
    }


@mcp.tool()
def get_rounds(
    school: str,
    team: str,
    caselist: str = "hsld26"
) -> dict:
    """Retrieve disclosed round reports."""
    return {
        "rounds": request(
            team_endpoint(caselist, school, team)
            + "/rounds"
        ).json()
    }


@mcp.tool()
def get_citations(
    school: str,
    team: str,
    caselist: str = "hsld26"
) -> dict:
    """Retrieve a team's disclosed citations."""
    return {
        "citations": request(
            team_endpoint(caselist, school, team)
            + "/cites"
        ).json()
    }


@mcp.tool()
def read_document(
    download_path: str,
    offset: int = 0,
    max_chars: int = 20000
) -> dict:
    """Read text from a disclosed Word document."""
    if not download_path.lower().endswith(".docx"):
        raise ValueError("Only DOCX files are supported.")

    if offset < 0:
        raise ValueError("Offset must be nonnegative.")

    max_chars = max(1, min(max_chars, 50000))

    response = request(
        "download",
        {"path": download_path}
    )

    document = Document(io.BytesIO(response.content))
    text = "\n".join(p.text for p in document.paragraphs)
    end = min(offset + max_chars, len(text))

    return {
        "path": download_path,
        "text": text[offset:end],
        "total_characters": len(text),
        "next_offset": end if end < len(text) else None
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
