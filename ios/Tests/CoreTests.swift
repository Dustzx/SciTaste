import XCTest
@testable import SciTaste
final class CoreTests: XCTestCase {
    func testDeskPulse() throws {
        let data = Data(#"{"version":4,"due":1,"lastDue":12345}"#.utf8)
        let pulse = try JSONDecoder().decode(DeskPulse.self, from: data)
        XCTAssertEqual(pulse.version, 4)
        XCTAssertEqual(pulse.due, 1)
    }
    func testDesk() throws {
        let json = #"{"title":"Tavi","body":"note","actions":[{"label":"Ask","op":"tavi","confirm":"Review","hint":"Question"}]}"#
        let card = try JSONDecoder().decode(DeskCard.self, from: Data(json.utf8))
        XCTAssertEqual(card.actions.first?.op, "tavi")
    }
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
    func testHistory() throws {
        var state = ThreadState()
        state.draft = "draft"
        try state.update(2, [["question","reply","qwen"]], "qwen", true)
        XCTAssertEqual(state.draft, "draft")
        XCTAssertEqual(state.receiver, "qwen")
        XCTAssertThrowsError(try state.update(1, [], "", true))
        XCTAssertThrowsError(try state.update(3, [["missing"]], "", true))
        XCTAssertEqual(state.turns.first?.reply, "reply")
        try state.update(3, [], "", true)
        XCTAssertTrue(state.turns.isEmpty)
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
