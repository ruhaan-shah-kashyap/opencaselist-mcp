# OpenCaselist MCP

<p align="left">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.12%2B-blue" alt="Python 3.12+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License"></a>
  <a href="https://modelcontextprotocol.io/"><img src="https://img.shields.io/badge/protocol-MCP-purple" alt="Model Context Protocol"></a>
</p>

I built OpenCaselist MCP to connect an MCP-compatible AI assistant to [OpenCaselist](https://opencaselist.com) and a local collection of debate evidence. It can search and browse the wiki, parse debate documents, index cards locally, search those cards, and export selected evidence into a Word packet.

The server uses the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) over standard input/output (stdio).

## Features

- **Search OpenCaselist:** Find teams, schools, tournaments, rounds, topics, arguments, and disclosed files.
- **Browse debate records:** Get round details such as teams, judge, tournament, and disclosed-file links.
- **List team disclosures:** See a team's disclosed files and links to the relevant rounds.
- **Parse Word files:** Extract cards from Verbatim-style and general debate `.docx` files.
- **Create a local evidence index:** Store parsed cards in a local SQLite full-text search database.
- **Search cards:** Search indexed cards by tag, citation, or card text. Filters include team, school, tournament, side, year, topic, source file, and card type.
- **Download a specific file:** Download an individual disclosed `.docx` file when the user asks for it and OpenCaselist credentials are configured.
- **Build evidence packets:** Export selected indexed cards into a Verbatim-style `.docx` file.

## MCP tools

| Tool | What it does |
|---|---|
| `search_opencaselist` | Search the wiki and return matching pages, metadata, and file links. |
| `get_round_metadata` | Get details about a round or team page, including disclosed files. |
| `get_team_files` | List a team's disclosed files and round links. |
| `download_docx` | Download one specifically requested Word file. |
| `parse_debate_docx` | Parse a local `.docx` file and add its cards to the local index. |
| `search_cards` | Search cards that have already been indexed locally. |
| `build_card_packet` | Export selected card IDs into a formatted Word packet. |
| `open_result_location` | Return source links and location information for an indexed card. |

**Typical workflow:** search the wiki, inspect a team or round, download a specific file if requested, parse it, search the local index, and export the cards you want.

Wiki search and browsing work without logging in. Credentials are only needed for file downloads.

## Requirements

- Python 3.12 or newer
- An MCP-compatible client, such as Claude Desktop
- An OpenCaselist account if you want to use the file-download tool

## Installation

Clone the repository and open the project folder:

```bash
git clone https://github.com/ruhaan-shah-kashyap/opencaselist-mcp.git
cd opencaselist-mcp
```

### Recommended: uv

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) if needed, then run:

```bash
uv sync
```

### Alternative: pip

Create a virtual environment and install the dependencies:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate it with:

```powershell
.venv\\Scripts\\activate
```

## Configuration

You can use wiki search and browsing without credentials.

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

The client stores its reusable wiki session here:

```text
~/.opencaselist-mcp/wiki_session.json
```

Downloaded files and generated packets are stored here:

```text
~/.opencaselist-mcp/downloads/
~/.opencaselist-mcp/packets/
```

See [docs/AUTH.md](docs/AUTH.md) for more about authentication, session handling, and credential scope.

## Connect to Claude Desktop

1. Install the project and its dependencies.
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

If you do not need file downloads, you can leave out the username and password environment variables. The server also loads values from a local `.env` file when it starts.

A starter configuration is included at [claude_desktop_config.json.example](claude_desktop_config.json.example). It is a template, so update the paths and credentials for your machine before using it. This repository does not include a machine-specific `.mcp.json`.

## Local evidence index

When you run `parse_debate_docx`, the server extracts cards and saves them in a local index. The index stays on the machine between sessions:

```text
~/.opencaselist-mcp/index.db
```

The parser recognizes Verbatim paragraph styles such as Pocket, Hat, Block, Tag, Cite, and Verbatim. It also has heuristic support for regular Word documents that use formatting such as bold tags and citation-like paragraphs.

The index stays on the computer running the MCP server. It is not uploaded to OpenCaselist or to this repository.

## Responsible access

- **Downloads:** The download tool is for individual files the user specifically requests, not bulk crawling.
- **Robots rules:** Downloads check the site's `robots.txt` rules first. If `robots.txt` cannot be reached, the current implementation allows the request to continue.
- **Request pacing:** Wiki requests are rate-limited, with a minimum interval between requests.
- **HTTPS:** The configured OpenCaselist base URL must use HTTPS. Credentials are not sent over plain HTTP.
- **Credentials:** Login credentials are sent to the configured OpenCaselist host and are not intentionally logged or forwarded to third-party services. Session cookies are stored locally.

Use the service in line with OpenCaselist's terms, policies, and applicable rules for handling disclosed debate materials.

## Development

Install development dependencies:

```bash
uv sync --dev
```

Or, with an activated virtual environment:

```bash
pip install -r requirements-dev.txt
```

Run the tests:

```bash
pytest --tb=short -q
```

Run the MCP server directly:

```bash
python server.py
```

The GitHub Actions workflow runs the test suite on Python 3.12 and 3.13 for pushes to `main` and pull requests targeting `main`.

## Project structure

| Path | What it contains |
|---|---|
| `server.py` | Main MCP server and tool definitions |
| `wiki_client.py` | OpenCaselist wiki client, authentication, and downloads |
| `docx_parser.py` | Word document parsing |
| `local_index.py` | Local SQLite full-text search index |
| `packet_builder.py` | Word evidence-packet generation |
| `models.py` | Shared data models |
| `tests/` | Automated tests |
| `docs/AUTH.md` | Authentication and session documentation |

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE) for the license terms and original copyright notice.