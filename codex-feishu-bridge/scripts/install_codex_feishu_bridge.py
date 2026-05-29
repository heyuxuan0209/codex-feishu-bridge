#!/usr/bin/env python3
import argparse
import getpass
import os
import plistlib
import re
import shutil
import subprocess
from pathlib import Path


DEFAULT_APP_DIR = Path.home() / ".lark-channel-codex"
DEFAULT_LABEL = f"com.{getpass.getuser()}.lark-channel-codex"


def run(cmd, *, check=True, env=None):
    print("+", " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, check=check, env=env)


def require_tool(name):
    path = shutil.which(name)
    if not path:
        raise SystemExit(f"missing required tool: {name}")
    return Path(path)


def bridge_paths(app_dir):
    runtime = app_dir / "bridge-runtime"
    package = runtime / "node_modules" / "lark-channel-bridge"
    cli = package / "dist" / "cli.js"
    bin_path = package / "bin" / "lark-channel-bridge.mjs"
    return runtime, package, cli, bin_path


def install_bridge(app_dir, package_spec):
    require_tool("node")
    require_tool("npm")
    require_tool("codex")
    runtime, package, cli, _ = bridge_paths(app_dir)
    app_dir.mkdir(parents=True, exist_ok=True)
    runtime.mkdir(parents=True, exist_ok=True)
    run(["npm", "install", "--prefix", str(runtime), package_spec])
    if not cli.exists():
        raise SystemExit(f"bridge CLI bundle not found: {cli}")
    patch_cli(cli, app_dir)
    print(f"installed patched Codex bridge at {package}")


def patch_cli(cli, app_dir):
    text = cli.read_text()
    backup = cli.with_suffix(".js.upstream-backup")
    if not backup.exists():
        backup.write_text(text)

    text = re.sub(
        r'var appDir = join\(homedir\(\), "\.lark-channel"\);',
        f'var appDir = "{str(app_dir)}";',
        text,
        count=1,
    )

    codex_translate = """function* translateEvent(raw) {
  if (!raw || typeof raw !== "object") return;
  const evt = raw;
  if (evt.type === "thread.started") {
    yield {
      type: "system",
      sessionId: evt.thread_id,
      cwd: process.cwd(),
      model: evt.model
    };
    return;
  }
  if (evt.type === "item.completed" && evt.item?.type === "agent_message" && typeof evt.item.text === "string") {
    if (evt.item.text) yield { type: "text", delta: evt.item.text };
    return;
  }
  if (evt.type === "turn.completed") {
    if (evt.usage) {
      yield {
        type: "usage",
        inputTokens: evt.usage.input_tokens,
        outputTokens: evt.usage.output_tokens
      };
    }
    yield { type: "done", sessionId: evt.thread_id };
    return;
  }
  if (evt.type === "error") {
    yield { type: "error", message: evt.message ?? JSON.stringify(evt) };
  }
}

// src/agent/claude/adapter.ts"""

    text = re.sub(
        r"function\* translateEvent\(raw\) \{.*?\n\}\n\n// src/agent/claude/adapter\.ts",
        codex_translate,
        text,
        count=1,
        flags=re.S,
    )

    replacements = {
        'id = "claude";': 'id = "codex";',
        'displayName = "Claude Code";': 'displayName = "Codex";',
        'this.binary = opts.binary ?? "claude";': 'this.binary = opts.binary ?? "codex";',
        'const args = [\n      "-p",\n      opts.prompt,\n      "--output-format",\n      "stream-json",\n      "--verbose",\n      "--permission-mode",\n      opts.permissionMode ?? "bypassPermissions",\n      "--append-system-prompt",\n      BRIDGE_SYSTEM_PROMPT\n    ];': 'const args = [\n      "exec",\n      "--skip-git-repo-check",\n      "--json",\n      "--color",\n      "never",\n      "-C",\n      opts.cwd ?? process.cwd()\n    ];\n    args.push(opts.prompt);',
        '`failed to spawn claude: ${err.message}`': '`failed to spawn codex: ${err.message}`',
        '`claude exited with code ${exitCode}${detail}`': '`codex exited with code ${exitCode}${detail}`',
        '`claude runtime error: ${runtimeError.message}`': '`codex runtime error: ${runtimeError.message}`',
        "未找到 claude CLI": "未找到 codex CLI",
        "failed to spawn claude": "failed to spawn codex",
        "claude exited with code": "codex exited with code",
        "claude runtime error": "codex runtime error",
    }
    for old, new in replacements.items():
        if old in text:
            text = text.replace(old, new)

    text = re.sub(r'\n    if \(opts\.sessionId\) args\.push\("--resume", opts\.sessionId\);', "", text)
    text = re.sub(r'\n    if \(opts\.model\) args\.push\("--model", opts\.model\);', "", text)

    if 'opts.binary ?? "codex"' not in text or 'codex exited with code' not in text:
        raise SystemExit("patch verification failed; upstream bridge layout may have changed")
    cli.write_text(text)


def run_foreground(app_dir):
    _, _, _, bin_path = bridge_paths(app_dir)
    if not bin_path.exists():
        raise SystemExit("run install first")
    run(["node", str(bin_path), "run"])


def plist_path(label):
    return Path.home() / "Library" / "LaunchAgents" / f"{label}.plist"


def service_env_path():
    codex = require_tool("codex")
    entries = [
        str(codex.parent),
        "/usr/local/bin",
        "/opt/homebrew/bin",
        "/usr/bin",
        "/bin",
        "/usr/sbin",
        "/sbin",
    ]
    seen = []
    for entry in entries:
        if entry not in seen:
            seen.append(entry)
    return ":".join(seen)


def service_install(app_dir, label):
    node = require_tool("node")
    require_tool("codex")
    _, _, _, bin_path = bridge_paths(app_dir)
    if not bin_path.exists():
        raise SystemExit("run install first")
    logs = app_dir / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    plist = {
        "Label": label,
        "ProgramArguments": [
            str(node),
            str(bin_path),
            "run",
            "--skip-check-lark-cli",
        ],
        "WorkingDirectory": str(Path.home()),
        "RunAtLoad": True,
        "KeepAlive": True,
        "StandardOutPath": str(logs / "daemon-stdout.log"),
        "StandardErrorPath": str(logs / "daemon-stderr.log"),
        "EnvironmentVariables": {
            "HOME": str(Path.home()),
            "PATH": service_env_path(),
        },
    }
    path = plist_path(label)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        plistlib.dump(plist, f, sort_keys=False)
    service_stop(label, allow_missing=True)
    run(["launchctl", "bootstrap", f"gui/{os.getuid()}", str(path)])
    print(f"installed and started LaunchAgent: {label}")
    print(f"plist: {path}")


def service_stop(label, allow_missing=False):
    result = run(
        ["launchctl", "bootout", f"gui/{os.getuid()}/{label}"],
        check=False,
    )
    if result.returncode != 0 and not allow_missing:
        raise SystemExit(result.returncode)


def service_start(label):
    path = plist_path(label)
    if not path.exists():
        raise SystemExit(f"plist not found: {path}")
    run(["launchctl", "bootstrap", f"gui/{os.getuid()}", str(path)])


def service_uninstall(label):
    service_stop(label, allow_missing=True)
    path = plist_path(label)
    if path.exists():
        path.unlink()
        print(f"removed {path}")


def status(app_dir, label):
    print("LaunchAgent:")
    run(["launchctl", "print", f"gui/{os.getuid()}/{label}"], check=False)
    _, _, _, bin_path = bridge_paths(app_dir)
    if bin_path.exists():
        print("\nBridge processes:")
        run(["node", str(bin_path), "ps"], check=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--app-dir", default=str(DEFAULT_APP_DIR))
    parser.add_argument("--label", default=DEFAULT_LABEL)
    parser.add_argument("--package", default="lark-channel-bridge@latest")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("install")
    sub.add_parser("run")
    sub.add_parser("service-install")
    sub.add_parser("service-stop")
    sub.add_parser("service-start")
    sub.add_parser("service-uninstall")
    sub.add_parser("status")
    args = parser.parse_args()
    app_dir = Path(args.app_dir).expanduser()

    if args.cmd == "install":
        install_bridge(app_dir, args.package)
    elif args.cmd == "run":
        run_foreground(app_dir)
    elif args.cmd == "service-install":
        service_install(app_dir, args.label)
    elif args.cmd == "service-stop":
        service_stop(args.label)
    elif args.cmd == "service-start":
        service_start(args.label)
    elif args.cmd == "service-uninstall":
        service_uninstall(args.label)
    elif args.cmd == "status":
        status(app_dir, args.label)


if __name__ == "__main__":
    main()
