# SciTaste for iPhone and iPad · 0.6.0 preview

After signing and installing, choose 在手机上使用 AI for direct text chat with an OpenAI or Beijing-region Model Studio API key. For the full desk, sign in on the desktop app and use 账号与设备 → 连接手机 to pair. A SciTaste account is optional.

This is a SwiftUI development project for iOS 16+. No signing identity is included.

1. Open `SciTaste.xcodeproj` on a Mac with Xcode. Select the SciTaste scheme, your own development team and a unique bundle identifier. Run on your device.

### Optional source launcher

2. On your trusted computer run `python3 SciTaste-Station.pyz` from the same release. Allow access only on a trusted network. The default reply is a local echo.
3. Tap **扫码连接电脑** and allow camera and local network access. Scan only your own computer's QR. The client checks the leaf certificate against the QR before redeeming the single-use code. If the device lacks live scanning, paste the ST2 payload under **其他连接方式**. Keep it private.
4. For real AI, enable providers on the computer before pairing. For example, with a signed-in Codex CLI and an empty sandbox directory, use `python3 SciTaste-Station.pyz --workspace /path/to/sandbox --codex`. Requests may consume quota. The assistant can read files it can access.

After a complete Codex or Qwen turn, choose the other enabled provider in the top menu. Inspect zero to twelve text turns and confirm before sending. Images stay out of the transfer. Use **返回原会话** to resume a provider's original session. Codex supports model and effort discovery and one small image per message.

本机钥匙串保存工作站地址、证书指纹和配对凭据。再次打开可点「连接上次的工作站」。地址变更或工作站重启后，请先解除配对再扫码。请配合 0.6.0 工作站使用。近期文字在工作站、浏览器与配对手机之间同步。草稿仅在本机内存中保留。使用 `--history personal` 可在工作站重启后读回文字。工作站及模型服务可能另行保留记录。共创榜支持文字提案、投票、查看图片和关联 PR，暂无提案图片上传。无需编译时可使用仓库中 clients/mobile/README.md 的 Safari 私网 HTTPS 方案。

Run `swift test` in this folder for parsing and transfer tests. On macOS run `bash test-simulator.sh` for the pairing entry smoke test. Camera, local network permission and real provider replies require device testing.

After pairing, open 科研工作台 for Tavi, role-based chat, prompt skills, account selection and community posts. See the [station guide](https://github.com/Dustzx/SciTaste/blob/clients-0.6.0/clients/mobile/README.md#科研工作台).
