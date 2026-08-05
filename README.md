# Codex Feishu Bridge Skill

> Deploy Codex CLI as a Feishu/Lark bot.

**English** · [中文](#中文)

## English

This repository contains a Codex Skill that helps deploy Codex CLI as a Feishu/Lark bot.

The skill installs a local patched `lark-channel-bridge` runtime, creates a Feishu/Lark bot through the bridge QR-code flow, and can configure a macOS `launchd` service so the bot runs in the background after login.

### What It Does

- Connects Feishu/Lark messages to local `codex exec`.
- Patches `lark-channel-bridge` locally because upstream currently targets Claude Code.
- Creates an isolated app directory at `~/.lark-channel-codex` by default.
- Installs a dedicated macOS LaunchAgent for background startup.
- Keeps idle behavior token-safe: the daemon only listens to Feishu/Lark and does not call Codex until a message reaches the bot.

### Use With Codex

Copy or install the `codex-feishu-bridge/` folder into your Codex skills directory, then ask Codex to use `$codex-feishu-bridge`.

Manual flow inside the skill directory:

```bash
python3 scripts/install_codex_feishu_bridge.py install
python3 scripts/install_codex_feishu_bridge.py run
python3 scripts/install_codex_feishu_bridge.py service-install
python3 scripts/install_codex_feishu_bridge.py status
```

### Prerequisites

- Node.js 20+
- npm
- Codex CLI installed and logged in
- Feishu/Lark mobile app for QR-code app creation
- macOS for the bundled LaunchAgent service commands

### Privacy

This repository does not include Feishu App IDs, App Secrets, user IDs, API keys, tokens, or local runtime configuration. Those are generated on the deployer's machine and stored under the deployer's local app directory.

Before publishing changes, scan for secrets:

```bash
rg -n "cli_[a-zA-Z0-9]+|ou_[a-zA-Z0-9]+|secret|token|api[_-]?key|/Users/" .
```

---

## 中文

本仓库包含一个 Codex Skill，帮助你把 Codex CLI 部署为飞书/Lark 机器人。

该 skill 会在本地安装一个打过补丁的 `lark-channel-bridge` 运行时，通过 bridge 的二维码流程创建一个飞书/Lark 机器人，并且可以配置一个 macOS `launchd` 服务，让机器人在登录后于后台运行。

### 功能说明

- 将飞书/Lark 消息连接到本地的 `codex exec`。
- 在本地为 `lark-channel-bridge` 打补丁，因为上游目前面向的是 Claude Code。
- 默认在 `~/.lark-channel-codex` 创建一个隔离的应用目录。
- 安装一个专用的 macOS LaunchAgent 用于后台启动。
- 保持空闲时对 token 友好：守护进程只监听飞书/Lark，在有消息到达机器人之前不会调用 Codex。

### 配合 Codex 使用

将 `codex-feishu-bridge/` 文件夹复制或安装到你的 Codex skills 目录，然后让 Codex 使用 `$codex-feishu-bridge`。

在 skill 目录内的手动流程：

```bash
python3 scripts/install_codex_feishu_bridge.py install
python3 scripts/install_codex_feishu_bridge.py run
python3 scripts/install_codex_feishu_bridge.py service-install
python3 scripts/install_codex_feishu_bridge.py status
```

### 前置条件

- Node.js 20+
- npm
- 已安装并登录的 Codex CLI
- 用于扫码创建应用的飞书/Lark 手机 App
- macOS（用于随附的 LaunchAgent 服务命令）

### 隐私

本仓库不包含飞书 App ID、App Secret、用户 ID、API key、token 或本地运行时配置。这些内容都在部署者自己的机器上生成，并存储在部署者的本地应用目录下。

在发布改动之前，先扫描是否有敏感信息：

```bash
rg -n "cli_[a-zA-Z0-9]+|ou_[a-zA-Z0-9]+|secret|token|api[_-]?key|/Users/" .
```

---

## 🔗 关注我 · Follow me

边做 AI 产品边把一手经验和思考公开分享，欢迎关注、来聊。<br>
I build AI products in public and share the notes here — come say hi:

<table>
  <tr>
    <td align="center"><b>小红书 · Xiaohongshu</b></td>
    <td align="center"><b>公众号 · WeChat</b></td>
    <td align="center"><b>抖音 · Douyin</b></td>
  </tr>
  <tr>
    <td align="center"><img src="assets/qr-xiaohongshu.jpg" width="210" alt="小红书 杰西卡"></td>
    <td align="center"><img src="assets/qr-wechat.jpg" width="180" alt="公众号 杰西卡聊AI"></td>
    <td align="center"><img src="assets/qr-douyin.jpg" width="210" alt="抖音 杰西卡"></td>
  </tr>
  <tr>
    <td align="center">杰西卡 · 小红书号 <code>111013749</code></td>
    <td align="center">搜「<b>杰西卡聊AI</b>」关注</td>
    <td align="center">@杰西卡 · 抖音号 <code>2179932674</code></td>
  </tr>
</table>

## License & 二开须知 · Contributing

MIT — 见 [LICENSE](LICENSE)。欢迎 **Star / Fork / Issue**，也欢迎二次开发、魔改、接进你自己的产品或工作流。**唯一的请求**：二开或转载时**注明出处**，并 **@ 一下我**（公众号 / 小红书「**杰西卡聊AI**」，主页见上）——让顺着来的人能找到源头，就是最好的感谢 🙏。

MIT licensed — see [LICENSE](LICENSE). **Star / Fork / Issues welcome**, and feel free to remix, modify, or build it into your own product or workflow. **One ask:** if you fork/remix or repost, please **credit the source and @ me** (Jessica · 杰西卡聊AI). That's the best thank-you 🙏.
