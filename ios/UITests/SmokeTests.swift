import XCTest
final class SmokeTests: XCTestCase {
    func testPairingEntry() {
        let app = XCUIApplication()
        app.launch()
        XCTAssertTrue(app.buttons["扫码连接电脑"].waitForExistence(timeout: 12))
    }
}
