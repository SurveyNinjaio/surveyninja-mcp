# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions of each skill and what
changed in them are in [`skills/CHANGELOG.md`](skills/CHANGELOG.md).

## [Unreleased]

### Changed

- Claude, ChatGPT and Cursor connect from their directories: the README and `docs/connect.md` link to the SurveyNinja
  cards in the Claude connectors directory, the ChatGPT plugin directory and Cursor Directory. ChatGPT installs from
  the plugin directory; developer mode stays as the manual option.
- The README shows where SurveyNinja is listed: the Claude connectors directory, the ChatGPT plugin directory, Cursor
  Directory and the official MCP Registry.
- The tool reference lists 183 tools, 7 of them only with an API key. New since 1.2.0: converting a website survey
  into a regular quiz, hiding an account template, a survey's display scenario on a website and the workspace's
  websites, the answer protocol, a link to an audio or video response, dismissing the suspicious answer mark,
  choosing who keeps a seat, and what paused after a plan change with sending the missed responses.

## [1.2.0] - 2026-11-26

### Added

- An Antigravity plugin with the server and the skills, installed with
  `agy plugin install https://github.com/surveyninjaio/surveyninja-mcp`. The plugin is the repository root:
  `.antigravity-plugin/plugin.json`, its README, `mcp_config.json`, `skills/` and the logo
  `assets/antigravity-icon.png`.
- `scripts/check.py` checks the Antigravity manifest: the fields the Marketplace needs, the logo, the README, the
  server address and the version.

## [1.1.0] - 2026-10-30

### Changed

- The Claude Code plugin is now the `plugin/` folder: the server, a copy of the skills, its README and the license.
  Installing it no longer copies the repository's scripts, tests and workflows. The install commands stay the same.
- Codex signs in with Allow access (`codex mcp login surveyninja`) instead of an API key from the environment.
- Three skills say what to do on an Allow access connection, where creating or changing a webhook and confirming a
  new email recipient are not offered: `webhook-setup`, `answer-notifications`, `integration-triage`.
- The tool reference lists 173 tools and marks the 7 that work only with an API key.

### Added

- `scripts/openai_package.py` builds the ChatGPT plugin package.

## [1.0.0] - 2026-10-24

### Added

- Connecting to the MCP server `https://mcp.surveyninja.io/mcp/v1` with Allow access (OAuth) or an API key, with
  steps for Claude, ChatGPT, Claude Code, Cursor, VS Code, Gemini CLI and Codex, and ready-made configs.
- The SurveyNinja skills, the same as in the catalog at [surveyninja.io/skills](https://surveyninja.io/skills).
- A Claude Code plugin and a Gemini CLI extension: the server and the skills in one install.
- The tool reference and starter phrases.
- Metadata for the official MCP Registry (`server.json`).
