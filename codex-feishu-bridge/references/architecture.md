# Architecture Notes

## Why a patch is needed

`lark-channel-bridge` is designed around Claude Code. It spawns `claude -p <prompt> --output-format stream-json --verbose` and translates Claude stream-json events into Feishu cards/messages.

Codex CLI exposes a different non-interactive protocol:

```bash
codex exec --skip-git-repo-check --json --color never -C <cwd> <prompt>
```

The installer patches the bridge runtime so the existing adapter:

- identifies itself as `Codex`
- checks `codex --version`
- spawns `codex exec --json`
- translates Codex JSONL:
  - `thread.started` -> bridge `system`
  - `item.completed` with `agent_message` -> bridge `text`
  - `turn.completed` -> bridge `usage` and `done`

## Token behavior

The daemon holds a Feishu/Lark WebSocket connection open. That is not a Codex model call. Tokens are consumed only when a message reaches the bot and the bridge spawns `codex exec`.

## macOS background service

Use a dedicated LaunchAgent rather than the upstream `start` command because the upstream plist is hard-coded around the default bridge paths and may omit the user's Codex CLI install directory from PATH.

The dedicated plist runs:

```bash
node ~/.lark-channel-codex/bridge-runtime/node_modules/lark-channel-bridge/bin/lark-channel-bridge.mjs run --skip-check-lark-cli
```

with environment:

```text
HOME=<user home>
PATH=<codex dir>:/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin
```
