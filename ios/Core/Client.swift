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
    var agents: [String]?
    var models: [Model]?
}

final class Client {
    let url: URL
    private let session: URLSession
    private var key: String
    private init(_ url: URL, _ ticket: Ticket) {
        self.url = url
        key = ticket.nonce
        let config = URLSessionConfiguration.ephemeral
        config.urlCredentialStorage = nil
        config.httpShouldSetCookies = false
        session = URLSession(configuration: config, delegate: Pin(ticket.pin), delegateQueue: nil)
    }
    deinit { session.invalidateAndCancel() }
    static func connect(_ ticket: Ticket) async throws -> (Client, [String]) {
        for route in ticket.routes {
            let client = Client(route, ticket)
            guard (try? await client.post("probe", [:], timeout: 5)) != nil else { continue }
            let response = try await client.post("pair", [:], timeout: 12)
            guard let key = response.key, let agents = response.agents, !agents.isEmpty else {
                throw Failure("请重新生成配对码")
            }
            client.key = key
            return (client, agents)
        }
        throw Failure("无法验证工作站，请检查网络、局域网权限和二维码")
    }
    func post(_ path: String, _ body: [String:String], timeout: Double = 195) async throws -> Response {
        var request = URLRequest(url: url.appendingPathComponent(path), timeoutInterval: timeout)
        request.httpMethod = "POST"
        request.setValue("Bearer " + (path == "probe" ? "" : key), forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONEncoder().encode(body)
        let (data, response) = try await session.data(for: request)
        let value = try JSONDecoder().decode(Response.self, from: data)
        guard (response as? HTTPURLResponse)?.statusCode == 200 else {
            throw Failure(value.error ?? "配对失败，请刷新电脑配对页或重启配对程序")
        }
        return value
    }
}
#endif
