# OpenCaselist MCP

<p align="left">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.12%2B-blue" alt="Python 3.12+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License"></a>
  <a href="https://modelcontextprotocol.io/"><img src="https://img.shields.io/badge/protocol-MCP-purple" alt="Model Context Protocol"></a>
</p>

OpenCaselist MCP connects an MCP-compatible AI assistant to [OpenCaselist](https://opencaselist.com) and to a local library of debate evidence. Features include wiki search and browsing, parsing and indexing debate documents, searching indexed cards, and exporting selected cards into a Word packet.

The server uses the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) over standard input/output (stdio).

## Features

- **Search OpenCaselist:** Search for teams, schools, tournaments, rounds, topics, arguments, and disclosed files.
- **Browse debate records:** Retrieve round metadata, including teams, judge, tournament, and disclosed-file links.
- **List team disclosures:** View a team's disclosed files and corresponding round links.
- **Parse Word files:** Extract cards from Verbatim-style and general debate `.docx` files.
- **Build a local evidence index:** Store parsed cards in a local SQLite full-text search database.
- **Search cards:** Search indexed cards by tag, citation, or card text. Filterable metadata includes team, school, tournament, side, year, topic, source file, and card type.
- **Download specified files:** Download an individual disclosed `.docx` file when the user explicitly requests it and OpenCaselist credentials are configured.
- **Build evidence packets:** Export selected indexed cards to a Verbatim-style `.docx` file.

## Available MCP tools

| Tool | Description |
|---|---|
| `search_opencaselist` | Search the OpenCaselist wiki and return matching pages, metadata, and file links. |
| `get_round_metadata` | Retrieve round or team-page details, including disclosed files. |
| `get_team_files` | List disclosed files and round links for a team. |
| `download_docx` | Download one specifically requested Word file. |
| `parse_debate_docx` | Parse a local `.docx` file and add its cards to the local index. |
| `search_cards` | Search cards already in the local index. |
| `build_card_packet` | Export selected card IDs into a formatted Word packet. |
| `open_result_location` | Return source links and location metadata for an indexed card. |

**Typical workflow:** search the wiki → inspect a team or round → download a specific file if needed → parse it → search the local index → export selected cards into a packet.

Wiki search and browsing do not require login. Credentials are only needed for file downloads.

## Requirements

- Python 3.12 or newer
- An MCP-compatible client, such as Claude Desktop
- An OpenCaselist account only if you plan to use the file-download tool

## Installation

Clone this repository and enter the project directory:

```bash
git clone https://github.com/ruhaan-shah-kashyap/opencaselist-mcp.git
cd opencaselist-mcp
```

### Recommended: uv

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) if it is not already installed, then run:

```bash
uv sync
```

### Alternative: pip

Create and activate a virtual environment, then install the dependencies:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with:

```powershell
.venv\\Scripts\\activate
```

## Configuration

The server can run without credentials for wiki search and browsing.

To enable file downloads, create a local `.env` file from the example:

```bash
cp .env.example .env
```

Then add your OpenCaselist login details:

```dotenv
OPENCASELIST_BASE_URL=https://opencaselist.com
OPENCASELIST_USERNAME=your_username
OPENCASELIST_PASSWORD=your_password
```

Keep this file private. It is excluded by `.gitignore`; do not commit credentials or session cookies.

The client stores its reusable wiki session under:

```text
~/.opencaselist-mcp/wiki_session.json
```

Downloaded files and generated packets are stored under:

```text
~/.opencaselist-mcp/downloads/
~/.opencaselist-mcp/packets/
```

See [docs/AUTH.md](docs/AUTH.md) for details about authentication, session handling, and credential scope.

## Connect to Claude Desktop

1. Install the project and dependencies using the steps above.
2. Open the Claude Desktop configuration file for your operating system.
3. Add an `opencaselist` entry under `mcpServers`.
4. Replace the example paths with the absolute path to your local project.
5. Restart Claude Desktop.

Configuration file locations:

| Operating system | Configuration file |
|---|---|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\\Claude\\claude_desktop_config.json` |
| Linux | `~/.config/Claude/claude_desktop_config.json` |

Example configuration:

```json
{
  "mcpServers": {
    "opencaselist": {
      "command": "/absolute/path/to/opencaselist-mcp/.venv/bin/python",
      "args": ["/absolute/path/to/opencaselist-mcp/server.py"],
      "env": {
        "OPENCASELIST_BASE_URL": "https://opencaselist.com",
        "OPENCASELIST_USERNAME": "your_username",
        "OPENCASELIST_PASSWORD": "your_password"
      }
    }
  }
}
```

If you do not need file downloads, the username and password environment variables can be omitted. The server also loads values from a local `.env` file when it starts.

A starter file is provided at [claude_desktop_config.json.example](claude_desktop_config.json.example). It is a template; edit the paths and credentials for your machine before using it. This repository does not include a machine-specific `.mcp.json`.

## Local evidence index

When you run `parse_debate_docx`, the server extracts cards and indexes them locally. The index persists between sessions in:

```text
~/.opencaselist-mcp/index.db
```

The parser recognizes Verbatim paragraph styles such as Pocket, Hat, Block, Tag, Cite, and Verbatim. It also has heuristic support for generic Word documents that use formatting such as bold tags and citation-like paragraphs.

The index is local to the machine running the MCP server. It is not uploaded to OpenCaselist or to this repository.

## Responsible access

- **User-directed downloads:** the download tool is intended for individual files the user explicitly requests; it is not a bulk-crawling tool.
- **Robots rules:** file downloads check the site's `robots.txt` rules before proceeding. If `robots.txt` cannot be reached, the current implementation allows the request to continue.
- **Request pacing:** outgoing wiki requests are rate-limited, with a minimum interval between requests.
- **HTTPS:** the configured OpenCaselist base URL must use HTTPS. Credentials are not sent over plain HTTP.
- **Credential handling:** credentials are sent to the configured OpenCaselist host for login and are not intentionally logged or forwarded to third-party services. Session cookies are stored locally.

Use the service in accordance with OpenCaselist's terms, policies, and applicable rules for handling disclosed debate materials.

## Development

Install development dependencies:

```bash
uv sync --dev
```

Or, with an activated virtual environment:

```bash
pip install -r requirements-dev.txt
```

Run the test suite:

```bash
pytest --tb=short -q
```

Run the MCP server directly:

```bash
python server.py
```

The GitHub Actions workflow runs the test suite on Python 3.12 and 3.13 for pushes to `main` and pull requests targeting `main`.

## Project structure

| Path | Description |
|---|---|
| `server.py` | Main MCP server and tool definitions |
| `wiki_client.py` | OpenCaselist wiki client, authentication, and downloads |
| `docx_parser.py` | Word-document parsing |
| `local_index.py` | Local SQLite full-text card index |
| `packet_builder.py` | Word evidence-packet generation |
| `models.py` | Shared data models |
| `tests/` | Automated tests |
| `docs/AUTH.md` | Authentication and session documentation |

## License and attribution

This project is distributed under the MIT License. See [LICENSE](LICENSE) for the license terms and the original copyright notice.
