import XCTest
final class SmokeTests: XCTestCase {
    func testPairingEntry() {
        let app = XCUIApplication()
        app.launch()
        XCTAssertTrue(app.buttons["扫码连接电脑"].waitForExistence(timeout: 12))
        app.buttons["在手机上使用 AI"].tap()
        XCTAssertTrue(app.secureTextFields["个人 API Key"].waitForExistence(timeout: 8))
        XCTAssertFalse(app.buttons["发送"].isEnabled)
    }
}
