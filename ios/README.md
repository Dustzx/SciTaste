# SciTaste for iPhone and iPad · 0.4.2 preview

This is a SwiftUI development project for iOS 16+. No signing identity is included.

1. Open `SciTaste.xcodeproj` on a Mac with Xcode. Select the SciTaste scheme, your own development team and a unique bundle identifier. Run on your device.
2. On your trusted computer run `python3 SciTaste-Station.pyz` from the same release. Allow access only on a trusted network. The default reply is a local echo.
3. Tap **扫码连接电脑** and allow camera and local network access. Scan only your own computer's QR. The client checks the leaf certificate against the QR before redeeming the single-use code. If the device lacks live scanning, paste the ST2 payload under **其他连接方式**. Keep it private.
4. For real AI, enable providers on the computer before pairing. For example, with a signed-in Codex CLI and an empty sandbox directory, use `python3 SciTaste-Station.pyz --workspace /path/to/sandbox --codex`. Requests may consume quota. The assistant can read files it can access.

After a complete Codex or Qwen turn, choose the other enabled provider in the top menu. Inspect zero to twelve text turns and confirm before sending. Images stay out of the transfer. Use **返回原会话** to resume a provider's original session. Codex supports model and effort discovery and one small image per message.

本预览仅在内存中保留连接、草稿和本页记录。退出后重启配对程序并重新扫码。工作站及模型服务可能另行保留记录。暂未实现 Android 的持久配对和社区提案管理。无需编译时可使用仓库中 clients/mobile/README.md 的 Safari 私网 HTTPS 方案。

Run `swift test` in this folder for parsing and transfer tests. On macOS run `bash test-simulator.sh` for the pairing entry smoke test. Camera, local network permission and real provider replies require device testing.
