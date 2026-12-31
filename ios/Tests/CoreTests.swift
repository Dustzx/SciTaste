import XCTest
@testable import SciTaste
final class CoreTests: XCTestCase {
    func testTicket() throws {
        let pin = String(repeating: "a", count: 64)
        let code = String(repeating: "_", count: 32)
        let value = "ST2|192.0.2.1,2001:db8::1|8060|\(pin)|\(code)"
        XCTAssertEqual(try Ticket(value).routes.last?.absoluteString, "https://[2001:db8::1]:8060")
        for bad in ["", "host", "127.0.0.1@host", "127.0.0.1/path"] {
            XCTAssertThrowsError(try Ticket(value.replacingOccurrences(of: "192.0.2.1", with: bad)))
        }
        XCTAssertThrowsError(try Ticket(value + "|extra"))
    }
    func testTransfer() {
        var state = ThreadState()
        state.draft = "next"
        state.turns = (0...12).map { Turn(prompt: "私密-\($0)!", reply: "yes", agent: "codex") }
        XCTAssertEqual(state.preview(0), "next")
        XCTAssertFalse(state.preview(13).contains("私密-0!"))
        XCTAssertTrue(state.preview(1).contains("私密-12!"))
        XCTAssertFalse(state.preview(1).contains("私密-11!"))
    }
}
