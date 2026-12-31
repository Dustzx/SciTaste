#if os(iOS)
import Foundation
import CryptoKit
import Security

private final class Pin: NSObject, URLSessionTaskDelegate {
    let expected: String
    init(_ value: String) { expected = value }
    func urlSession(_ session: URLSession, didReceive challenge: URLAuthenticationChallenge,
                    completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void) {
        guard challenge.protectionSpace.authenticationMethod == NSURLAuthenticationMethodServerTrust,
              let trust = challenge.protectionSpace.serverTrust,
              let chain = SecTrustCopyCertificateChain(trust) as? [SecCertificate],
              let leaf = chain.first,
              SHA256.hash(data: SecCertificateCopyData(leaf) as Data).map({ String(format: "%02x", $0) }).joined() == expected
        else { completionHandler(.cancelAuthenticationChallenge, nil); return }
        completionHandler(.useCredential, URLCredential(trust: trust))
    }
    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}

struct Response: Decodable {
    var key, text, error, progress: String?
    var version: Int?
    var receiver: String?
    var turns: [[String]]?
    var persistent, busy: Bool?
    var agents: [String]?
    var models: [Model]?
    var items: [Proposal]?
    var cards: [DeskCard]?
    var deskPulse: DeskPulse?
    var due: Int?
    var more: Bool?
    var image: String?
}

private struct SavedStation: Codable {
    let url: URL
    let key, pin: String

    static var query: [String:Any] {
        [kSecClass as String: kSecClassGenericPassword,
         kSecAttrService as String: Bundle.main.bundleIdentifier ?? "SciTaste",
         kSecAttrAccount as String: "paired-station"]
    }

    static func read() -> SavedStation? {
        var options = query
        options[kSecReturnData as String] = true
        var result: CFTypeRef?
        guard SecItemCopyMatching(options as CFDictionary, &result) == errSecSuccess,
              let data = result as? Data else { return nil }
        return try? JSONDecoder().decode(Self.self, from: data)
    }

    func store() -> Bool {
        guard let data = try? JSONEncoder().encode(self) else { return false }
        var options = Self.query
        options[kSecValueData as String] = data
        options[kSecAttrAccessible as String] = kSecAttrAccessibleWhenUnlockedThisDeviceOnly
        return SecItemAdd(options as CFDictionary, nil) == errSecSuccess
    }
}

final class Client {
    let url: URL
    private let session: URLSession
    private var key: String
    static var saved: Bool { SavedStation.read() != nil }
    static func forget() -> Bool {
        let result = SecItemDelete(SavedStation.query as CFDictionary)
        return result == errSecSuccess || result == errSecItemNotFound
    }
    static func resume() async throws -> (Client, [String]) {
        guard let saved = SavedStation.read(), saved.url.scheme == "https" else {
            throw Failure("未找到工作站，请重新配对")
        }
        let client = Client(saved.url, saved.pin, saved.key)
        let (data, response) = try await client.request("agents", [String:String](), timeout: 10)
        guard (response as? HTTPURLResponse)?.statusCode == 200,
              let agents = try? JSONDecoder().decode([String].self, from: data), !agents.isEmpty
        else { throw Failure("配对已失效，请解除后重新扫码") }
        return (client, agents)
    }
    private init(_ url: URL, _ pin: String, _ credential: String) {
        self.url = url
        key = credential
        let config = URLSessionConfiguration.ephemeral
        config.urlCredentialStorage = nil
        config.httpShouldSetCookies = false
        session = URLSession(configuration: config, delegate: Pin(pin), delegateQueue: nil)
    }
    deinit { session.invalidateAndCancel() }
    static func connect(_ ticket: Ticket) async throws -> (Client, [String]) {
        for route in ticket.routes {
            let client = Client(route, ticket.pin, ticket.nonce)
            guard (try? await client.post("probe", [:], timeout: 5)) != nil else { continue }
            let response = try await client.post("pair", [:], timeout: 12)
            guard let key = response.key, let agents = response.agents, !agents.isEmpty else {
                throw Failure("请重新生成配对码")
            }
            client.key = key
            _ = SavedStation(url: route, key: key, pin: ticket.pin).store()
            return (client, agents)
        }
        throw Failure("无法验证工作站，请检查网络、局域网权限和二维码")
    }
    func post(_ path: String, _ body: [String:String], timeout: Double = 195) async throws -> Response {
        let (data, response) = try await request(path, body, timeout: timeout)
        let value = try JSONDecoder().decode(Response.self, from: data)
        guard (response as? HTTPURLResponse)?.statusCode == 200 else {
            throw Failure(value.error ?? "配对失败，请刷新电脑配对页或重启配对程序")
        }
        return value
    }
    func board(_ body: BoardRequest) async throws -> Response {
        let (data, response) = try await request("features", body, timeout: 20)
        let result = try JSONDecoder().decode(Response.self, from: data)
        guard (response as? HTTPURLResponse)?.statusCode == 200 else {
            throw Failure(result.error ?? "社区服务不可用")
        }
        return result
    }
    private func request<T: Encodable>(_ path: String, _ body: T, timeout: Double) async throws -> (Data, URLResponse) {
        var request = URLRequest(url: url.appendingPathComponent(path), timeoutInterval: timeout)
        request.httpMethod = "POST"
        request.setValue("Bearer " + (path == "probe" ? "" : key), forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONEncoder().encode(body)
        return try await session.data(for: request)
    }
}
#endif
