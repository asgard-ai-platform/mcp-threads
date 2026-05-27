# MCP mcp-threads

[![PyPI version](https://img.shields.io/pypi/v/mcp-threads)](https://pypi.org/project/mcp-threads/)
[![Python versions](https://img.shields.io/pypi/pyversions/mcp-threads)](https://pypi.org/project/mcp-threads/)
[![License](https://img.shields.io/github/license/asgard-ai-platform/mcp-threads)](https://github.com/asgard-ai-platform/mcp-threads/blob/main/LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-threads?style=social)](https://github.com/asgard-ai-platform/mcp-threads/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-threads)](https://github.com/asgard-ai-platform/mcp-threads/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-threads)](https://github.com/asgard-ai-platform/mcp-threads/commits/main)
[![MCP compatible](https://img.shields.io/badge/MCP-Compatible-10B981)](https://modelcontextprotocol.io/)

繁體中文: [README.zh-tw.md](README.zh-tw.md)

An MCP server that wraps the Threads API for AI assistants.

> **Disclaimer**: This project requires a valid Threads account token. It is intended for personal use and internal tooling only.

## What This Does

- Wraps key Threads API endpoints into MCP tools that AI assistants can call directly.
- Supports profile read, posts/replies/mentions listing, publishing limit check, and text posting.
- Provides a local stdio MCP server entrypoint for Claude Desktop / Claude Code style hosts.

## Quick Start

```bash
# 1) Sync dependencies
uv sync

# 2) Export token
export THREADS_TOKEN="<your-token>"

# 3) Start MCP stdio server
uv run mcp-threads serve
```

## Tools (6)

### `threads_profile_me` - Read the authenticated profile

Returns the authenticated Threads user profile.

### `threads_posts_list` - List your own posts

Returns posts created by the authenticated user.

### `threads_publishing_limit` - Read publishing quota

Returns quota usage and config for the authenticated user.

### `threads_mentions_list` - List posts that mention you

Returns public Threads posts that mention the authenticated user.

### `threads_replies_list` - List your replies

Returns replies created by the authenticated user.

### `threads_post_text` - Create and publish a text post

Creates a text post or reply and publishes it.

## Example

> **User:** 幫我看一下最近被提及的 Threads 貼文

Claude calls `threads_mentions_list` with the inferred parameters:

```json
{
  "fields": ["id", "text", "timestamp"],
  "limit": 10
}
```

> **Claude:** 最近有 10 則 mentions，我幫你整理成可讀摘要：...

## Requirements

- Python 3.14+
- [uv](https://github.com/astral-sh/uv)
- `THREADS_TOKEN`

## Installation

```bash
uv sync
```

## How to Get the Token

This project does not perform OAuth login or token exchange at runtime. You need to obtain a Threads account token through an external process, then export it as `THREADS_TOKEN`.

For local development, you can place the token in a shell environment or a `.env` file and run commands through `uv`.

## Usage

### As an MCP Server (Claude Desktop / Claude Code)

The repo includes `.mcp.json` for local MCP hosts:

```json
{
  "mcpServers": {
    "threads": {
      "command": "uv",
      "args": ["run", "mcp-threads", "serve"],
      "cwd": "${PWD}",
      "env": {
        "THREADS_TOKEN": "XXXXX"
      }
    }
  }
}
```

### Running the client directly (debugging)

```bash
# Show CLI help
uv run mcp-threads --help

# Start the MCP stdio server
uv run mcp-threads serve
```

## Development & Testing

```bash
# Sync dependencies
uv sync

# Read your profile
uv run mcp-threads me

# List your posts
uv run mcp-threads posts --limit 10

# Read publishing quota
uv run mcp-threads publishing-limit

# Read mentions
uv run mcp-threads mentions --limit 10

# Read replies
uv run mcp-threads replies --limit 10

# Publish a text post
uv run mcp-threads post-text "Hello from Threads API"
```

## Notes

- The project only uses `THREADS_TOKEN`; no other auth environment variables are required.
- `THREADS_USER_ID` is resolved automatically via `/me` when needed.
- Threads text posts are limited to 500 characters.
- Posts are created in two steps: create container, then publish.
- `serve` starts the MCP stdio server; `mcp-threads-server` is kept as a compatibility alias.

## License

This project uses the MIT License.
