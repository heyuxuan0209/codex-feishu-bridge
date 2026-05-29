# Codex Feishu Bridge Skill

This repository contains a Codex Skill that helps deploy Codex CLI as a Feishu/Lark bot.

The skill installs a local patched `lark-channel-bridge` runtime, creates a Feishu/Lark bot through the bridge QR-code flow, and can configure a macOS `launchd` service so the bot runs in the background after login.

## What It Does

- Connects Feishu/Lark messages to local `codex exec`.
- Patches `lark-channel-bridge` locally because upstream currently targets Claude Code.
- Creates an isolated app directory at `~/.lark-channel-codex` by default.
- Installs a dedicated macOS LaunchAgent for background startup.
- Keeps idle behavior token-safe: the daemon only listens to Feishu/Lark and does not call Codex until a message reaches the bot.

## Use With Codex

Copy or install the `codex-feishu-bridge/` folder into your Codex skills directory, then ask Codex to use `$codex-feishu-bridge`.

Manual flow inside the skill directory:

```bash
python3 scripts/install_codex_feishu_bridge.py install
python3 scripts/install_codex_feishu_bridge.py run
python3 scripts/install_codex_feishu_bridge.py service-install
python3 scripts/install_codex_feishu_bridge.py status
```

## Prerequisites

- Node.js 20+
- npm
- Codex CLI installed and logged in
- Feishu/Lark mobile app for QR-code app creation
- macOS for the bundled LaunchAgent service commands

## Privacy

This repository does not include Feishu App IDs, App Secrets, user IDs, API keys, tokens, or local runtime configuration. Those are generated on the deployer's machine and stored under the deployer's local app directory.

Before publishing changes, scan for secrets:

```bash
rg -n "cli_[a-zA-Z0-9]+|ou_[a-zA-Z0-9]+|secret|token|api[_-]?key|/Users/" .
```
