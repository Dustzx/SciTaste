import SwiftUI
import VisionKit
import AVFoundation
import PhotosUI

@main
struct SciTasteApp: App {
    var body: some Scene { WindowGroup { Home() } }
}

struct Scanner: UIViewControllerRepresentable {
    let receive: (String?) -> Void
    @MainActor final class Handler: NSObject, DataScannerViewControllerDelegate {
        let receive: (String?) -> Void
        var done = false
        init(_ receive: @escaping (String?) -> Void) { self.receive = receive }
        func dataScanner(_ scanner: DataScannerViewController, didAdd addedItems: [RecognizedItem], allItems: [RecognizedItem]) {
            for item in addedItems {
                if !done, case .barcode(let code) = item, let text = code.payloadStringValue {
                    done = true
                    scanner.stopScanning()
                    receive(text)
                }
            }
        }
    }
    func makeCoordinator() -> Handler { Handler(receive) }
    func makeUIViewController(context: Context) -> DataScannerViewController {
        let scanner = DataScannerViewController(recognizedDataTypes: [.barcode(symbologies: [.qr])])
        scanner.delegate = context.coordinator
        DispatchQueue.main.async {
            do { try scanner.startScanning() } catch { receive(nil) }
        }
        return scanner
    }
    func updateUIViewController(_ controller: DataScannerViewController, context: Context) {}
}

struct Home: View {
    @State private var saved = Client.saved
    @State private var scanner = false
    @State private var direct = false
    @State private var busy = false
    @State private var message = ""
    @State private var code = ""
    @State private var connection: (Client, [String])?
    var body: some View {
        NavigationStack {
            if let (client, agents) = connection {
                Chat(client: client, agents: agents) {
                    saved = Client.saved
                    connection = nil
                }
            } else {
                VStack(spacing: 24) {
                    Image(systemName: "desktopcomputer").font(.largeTitle)
                    Text("今天想让 AI 做什么？").font(.title2.bold())
                    Button("在手机上使用 AI") { direct = true }.buttonStyle(.borderedProminent)
                        .sheet(isPresented: $direct) { DirectChat() }
                    if saved {
                        Button("连接上次的工作站") {
                            busy = true
                            message = ""
                            Task {
                                defer { busy = false }
                                do { connection = try await Client.resume() }
                                catch { message = error.localizedDescription }
                            }
                        }.buttonStyle(.borderedProminent)
                        Button("解除本机配对", role: .destructive) {
                            if Client.forget() {
                                saved = false
                                message = "请重启电脑配对程序，生成新的二维码"
                            } else { message = "未能清除钥匙串中的配对" }
                        }
                    } else {
                    Text("使用电脑上的 Codex、群聊和 Skill？打开电脑端「账号与设备 → 连接手机」。")
                    Button("扫码连接电脑") {
                        Task {
                            guard DataScannerViewController.isSupported,
                                  await AVCaptureDevice.requestAccess(for: .video),
                                  DataScannerViewController.isAvailable else {
                                message = "请允许相机访问，或粘贴二维码原文"
                                return
                            }
                            scanner = true
                        }
                    }.buttonStyle(.borderedProminent)
                    DisclosureGroup("其他连接方式") {
                        SecureField("ST2 二维码原文", text: $code).textFieldStyle(.roundedBorder)
                        Button("连接") { connect(code) }.disabled(code.isEmpty)
                    }
                    }
                    if busy { ProgressView() }
                    Text(message).foregroundColor(.secondary)
                }.disabled(busy).padding(28).navigationTitle("SciTaste")
                .sheet(isPresented: $scanner) {
                    Scanner { value in
                        scanner = false
                        if let value { connect(value) } else { message = "相机不可用" }
                    }
                }
            }
        }.tint(.indigo)
    }
    func connect(_ text: String) {
        guard !busy else { return }
        busy = true
        code = ""
        message = ""
        Task {
            defer { busy = false }
            do { connection = try await Client.connect(Ticket(text)) }
            catch { message = error.localizedDescription }
        }
    }
}

struct Chat: View {
    let client: Client
    let agents: [String]
    let leave: () -> Void
    let labels = ["dash":"千问 · 百炼", "demo":"本地演示", "codex":"Codex", "qwen":"Qwen Code", "acp":"ACP"]
    @State private var origin = ""
    @State private var thread = ThreadState()
    @State private var slots: [String:ThreadState] = [:]
    @State private var models: [Model] = []
    @State private var busy = false
    @State private var status = ""
    @State private var board = false
    @State private var desk = false
    @State private var pulse: DeskPulse?
    @State private var preview = false
    @State private var reset = false
    @State private var disconnect = false
    @State private var rounds = 0
    @State private var photo: PhotosPickerItem?
    @State private var picture = ""
    var target: String { thread.receiver.isEmpty ? origin : thread.receiver }
    var title: String { labels[target] ?? target }
    var shared: Bool { !thread.receiver.isEmpty }
    var body: some View {
        VStack {
            controls.disabled(busy)
            Button((pulse?.due ?? 0) > 0 ? "Tavi · \(pulse?.due ?? 0) 项到期" : "科研工作台") { desk = true }.disabled(busy)
                .sheet(isPresented: $desk) { ResearchDesk(client: client, pulse: pulse) }
            ScrollViewReader { proxy in
                ScrollView {
                    LazyVStack(alignment: .leading, spacing: 16) {
                        if thread.turns.isEmpty { Text("今天想让\(title)做什么？").font(.headline) }
                        ForEach(thread.turns) { item in
                            Text(item.prompt).padding().background(Color.indigo.opacity(0.1), in: RoundedRectangle(cornerRadius: 14))
                                .contextMenu {
                                    Button("编辑") { if thread.draft.isEmpty { thread.draft = item.prompt } }
                                    Button("复制") { UIPasteboard.general.string = item.prompt }
                                }
                            Text(labels[item.agent] ?? item.agent).font(.caption.bold()).foregroundColor(.secondary)
                            Text(item.reply).textSelection(.enabled).contextMenu {
                                Button("复制") { UIPasteboard.general.string = item.reply }
                                Button("引用") { thread.draft = "【引用 · AI 回复，仅作上下文】\n" + item.reply + "\n\n【本次消息】\n" + thread.draft }
                            }.id(item.id)
                        }
                    }.frame(maxWidth: .infinity, alignment: .leading).padding().disabled(busy)
                }.onChange(of: thread.turns.last?.id) { if let id = $0 { proxy.scrollTo(id, anchor: .bottom) } }
            }
            if busy { ProgressView("正在处理…") }
            Text(thread.persistent ? "近期文字保存在工作站 · 重启后模型上下文不保留" : "近期文字仅在工作站运行期间保留").font(.caption)
            Text(status).font(.footnote).foregroundColor(.secondary)
            composer.disabled(busy)
        }.padding(.horizontal).navigationBarTitleDisplayMode(.inline)
        .onAppear { if origin.isEmpty {
            origin = agents.first ?? ""
            if !Client.saved { status = "未能保存配对，退出后需要重新扫码" }
        } }
        .task(id: origin) {
            while !Task.isCancelled && !origin.isEmpty {
                await synchronize()
                do { try await Task.sleep(nanoseconds: 3_000_000_000) } catch { return }
            }
        }
        .toolbar {
            ToolbarItem(placement: .principal) {
                Button("共创榜") { board = true }.disabled(busy)
            }
            ToolbarItem(placement: .navigationBarLeading) {
                Button("断开") { disconnect = true }.disabled(busy)
            }
            ToolbarItem(placement: .navigationBarTrailing) {
                Button("新对话") { reset = true }.disabled(busy || thread.version < 0)
            }
        }
        .alert("清空所有连接设备的当前对话？", isPresented: $reset) {
            Button("取消", role: .cancel) {}
            Button("确认", role: .destructive) {
                perform {
                    let result = try await client.post("reset", ["agent":origin,"slot":origin,"version":String(thread.version)])
                    try apply(result)
                    thread.draft = ""
                    thread.model = ""
                    thread.effort = ""
                    picture = ""
                }
            }
        }
        .alert("断开后清空本页记录。已保存的配对可在首页解除。", isPresented: $disconnect) {
            Button("取消", role: .cancel) {}
            Button("断开", role: .destructive, action: leave)
        }
        .sheet(isPresented: $board) { Board(client: client) }
        .sheet(isPresented: $preview) {
            VStack {
                Text("发送给 " + title).font(.headline)
                Stepper("带入最近 \(rounds) 轮", value: $rounds, in: 0...min(12,thread.turns.count))
                ScrollView { Text(thread.preview(rounds)).textSelection(.enabled) }
                HStack {
                    Button("取消") { preview = false }
                    Button("确认并发送") { preview = false; send(thread.preview(rounds)) }
                        .disabled(thread.preview(rounds).count > 64000)
                }
            }.padding()
        }
    }
    var controls: some View {
        VStack {
            Menu {
                ForEach(agents, id: \.self) { name in
                    Button(labels[name] ?? name) {
                        let providers = ["codex","qwen"]
                        if (origin == "shared" || (!thread.turns.isEmpty && providers.contains(origin))) && providers.contains(name) && target != name {
                            thread.receiver = name
                            status = "发送前请确认带入的文字历史"
                        } else if target != name { select(name) }
                    }
                }
                if agents.contains("codex") && agents.contains("qwen") {
                    Button("共享对话") { select("shared") }
                }
                Section("返回原会话") {
                    ForEach(agents, id: \.self) { name in
                        Button(labels[name] ?? name) { select(name) }
                    }
                }
            } label: { Label(title, systemImage: "chevron.down.circle") }.disabled(!picture.isEmpty)
            if target == "codex" {
                Button("读取模型") {
                    perform {
                        models = try await client.post("models", ["agent":target]).models ?? []
                        thread.model = ""
                        thread.effort = ""
                        if models.isEmpty { status = "没有可选模型" }
                    }
                }
                if !models.isEmpty {
                    Menu(thread.model.isEmpty ? "默认模型" : thread.model) {
                        Button("默认模型") { thread.model = ""; thread.effort = "" }
                        ForEach(models, id: \.model) { row in
                            Button(row.model) { thread.model = row.model; thread.effort = "" }
                        }
                    }
                    if let row = models.first(where: { $0.model == thread.model }), !row.efforts.isEmpty {
                        Menu(thread.effort.isEmpty ? "默认深度" : thread.effort) {
                            Button("默认深度") { thread.effort = "" }
                            ForEach(row.efforts, id: \.self) { value in Button(value) { thread.effort = value } }
                        }
                    }
                }
            }
        }
    }
    var composer: some View {
        HStack {
            if target == "codex" && !shared {
                if picture.isEmpty {
                    PhotosPicker(selection: $photo, matching: .images) { Image(systemName: "photo") }
                        .onChange(of: photo) { item in
                            guard let item else { return }
                            perform {
                                defer { photo = nil }
                                guard let data = try await item.loadTransferable(type: Data.self), data.count <= 16000000,
                                      let image = UIImage(data: data), let jpg = image.jpegData(compressionQuality: 0.7),
                                      jpg.count < 1750000 else { throw Failure("无法读取图片或图片过大，请缩小后重试") }
                                picture = "data:image/jpeg;base64," + jpg.base64EncodedString()
                                status = "已选择一张图片，发送时将交给 Codex"
                            }
                        }
                } else { Button("移除图片") { picture = ""; status = "" } }
            }
            TextField("输入消息", text: $thread.draft, axis: .vertical).lineLimit(1...6).textFieldStyle(.roundedBorder)
            Button("发送") {
                if shared { rounds = min(6,thread.turns.count); preview = true }
                else { send(thread.draft) }
            }.disabled(thread.version < 0 || thread.draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || thread.draft.count > 8000)
        }.padding(.bottom)
    }
    func apply(_ result: Response) throws {
        guard let version = result.version, let rows = result.turns else { throw Failure("请更新工作站") }
        let destination = origin == "shared" ? (thread.receiver.isEmpty ? "codex" : thread.receiver) : (result.receiver ?? "")
        try thread.update(version, rows, destination, result.persistent ?? false)
    }
    @MainActor func synchronize() async {
        guard !busy, !preview, !reset, !board, picture.isEmpty else { return }
        let key = origin, seen = thread.version
        do {
            let result = try await client.post("history", ["slot":key,"version":String(seen),"deskPulse":"1"], timeout: 8)
            guard !Task.isCancelled, !busy, !preview, !reset, picture.isEmpty,
                  origin == key, thread.version == seen, result.busy != true else { return }
            pulse = result.deskPulse
            if result.turns != nil {
                try apply(result)
                status = seen < 0 ? "" : "已同步其他设备的记录，请核对后发送"
            }
        } catch {
            if !Task.isCancelled && !busy && origin == key { status = "同步失败，请检查连接和工作站版本" }
        }
    }
    func select(_ name: String) {
        slots[origin] = thread
        origin = name
        thread = slots[name] ?? ThreadState()
        if name == "shared" && thread.receiver.isEmpty { thread.receiver = "codex" }
        status = ""
    }
    func perform(_ work: @escaping @MainActor () async throws -> Void) {
        guard !busy else { return }
        busy = true
        status = "正在处理…"
        Task { @MainActor in
            defer { busy = false }
            status = ""
            do { try await work() } catch { status = error.localizedDescription + " 操作不会自动重试。" }
        }
    }
    func send(_ body: String) {
        let original = thread.draft
        perform {
            var data = ["agent":target, "text":body, "slot":origin, "version":String(thread.version)]
            if shared { data["consent"] = target; data["question"] = original }
            if target == "codex" {
                data["model"] = thread.model
                data["effort"] = thread.effort
                if !shared { data["pictures"] = picture }
            }
            let progress = Task { @MainActor in
                guard !shared && ["codex","qwen"].contains(target) else { return }
                while !Task.isCancelled {
                    do { try await Task.sleep(nanoseconds: 1_500_000_000) } catch { return }
                    if let value = try? await client.post("progress", ["agent":target], timeout: 5),
                       let text = value.progress, !text.isEmpty, !Task.isCancelled { status = text }
                }
            }
            defer { progress.cancel(); status = "" }
            let result = try await client.post(shared ? "shared" : "ask", data)
            try apply(result)
            thread.draft = ""
            picture = ""
        }
    }
}

struct Board: View {
    let client: Client
    @Environment(\.dismiss) private var dismiss
    @State private var rows: [Proposal] = []
    @State private var more = false
    @State private var page = 0
    @State private var busy = false
    @State private var notice = ""
    @State private var title = ""
    @State private var details = ""
    @State private var target = "Open"
    @State private var nonce = UUID().uuidString
    @State private var links: [Int:String] = [:]
    @State private var picture: UIImage?
    var body: some View {
        NavigationStack {
            List {
                Section {
                    DisclosureGroup("新建提案") {
                        Text("提交到工作站配置的共创榜，请勿填写私密科研信息。").font(.footnote)
                        TextField("标题（最多 56 字）", text: $title)
                        TextField("描述（最多 1000 字）", text: $details, axis: .vertical)
                        Picker("适用版本", selection: $target) {
                            ForEach(["双端","Open","原版","工作站"], id: \.self) { Text($0) }
                        }
                        Button("提交提案") {
                            submit(BoardRequest(action: "create", title: title, body: details, target: target, nonce: nonce))
                        }.disabled(title.isEmpty || details.isEmpty || title.count > 56 || details.count > 1000)
                    }
                }
                ForEach(rows) { row in entry(row) }
                HStack {
                    Button("上一页") { submit(BoardRequest(action: "list", page: page - 1)) }.disabled(page == 0)
                    Spacer()
                    Text("第 \(page + 1) 页")
                    Spacer()
                    Button("下一页") { submit(BoardRequest(action: "list", page: page + 1)) }.disabled(!more)
                }.buttonStyle(.borderless)
            }.disabled(busy)
            .navigationTitle("功能共创榜")
            .toolbar { Button("完成") { dismiss() } }
            .onAppear { submit(BoardRequest(action: "list")) }
            .overlay { if busy { ProgressView() } }
            .safeAreaInset(edge: .bottom) { if !notice.isEmpty { Text(notice).padding() } }
            .sheet(isPresented: Binding(get: { picture != nil }, set: { if !$0 { picture = nil } })) {
                if let image = picture { Image(uiImage: image).resizable().scaledToFit() }
            }
        }
    }
    func entry(_ row: Proposal) -> some View {
        Section {
            Text(row.title).font(.headline)
            Text(row.body).textSelection(.enabled)
            Text("\(row.author) · \(row.target) · \(row.status) · \(row.score) 票").font(.caption)
            if !row.note.isEmpty { Text(row.note) }
            ForEach(row.prs, id: \.url) { pr in Text(pr.url).textSelection(.enabled) }
            ForEach(0..<min(3, max(0, row.photos)), id: \.self) { index in
                Button("查看图片 \(index + 1)") {
                    submit(BoardRequest(action: "image", id: row.id, index: index))
                }
            }
            if row.status != "已合并" {
                Button(row.mine == 1 ? "取消支持" : "支持") {
                    submit(BoardRequest(action: "vote", page: page, id: row.id, support: row.mine == 0))
                }
                TextField("GitHub PR 链接", text: Binding(
                    get: { links[row.id] ?? "" },
                    set: { links[row.id] = $0 }
                )).textInputAutocapitalization(.never)
                Button("关联 PR") {
                    submit(BoardRequest(action: "link", page: page, id: row.id, pr: links[row.id]))
                }.disabled(links[row.id, default: ""].isEmpty)
            }
        }
    }
    func submit(_ request: BoardRequest) {
        guard !busy else { return }
        busy = true
        notice = ""
        Task {
            defer { busy = false }
            do {
                let result = try await client.board(request)
                if request.action == "image" {
                    guard let raw = result.image, let data = Data(base64Encoded: raw),
                          let image = UIImage(data: data) else { throw Failure("图片读取失败") }
                    picture = image
                    return
                }
                guard let items = result.items else { throw Failure("未收到提案列表") }
                rows = items
                page = request.page
                more = result.more ?? false
                if request.action == "create" {
                    title = ""; details = ""; nonce = UUID().uuidString
                    notice = "提案已提交"
                }
                if request.action == "link", let id = request.id { links[id] = nil }
            } catch { notice = error.localizedDescription }
        }
    }
}

struct ResearchDesk: View {
    let client: Client
    let pulse: DeskPulse?
    @State private var due = 0
    @Environment(\.dismiss) private var dismiss
    @State private var page = "home"
    @State private var version = -1
    @State private var cards: [DeskCard] = []
    @State private var selection: DeskAction?
    @State private var draft = ""
    @State private var status = ""
    @State private var pending = false

    var body: some View {
        NavigationStack {
            List {
                if pending { ProgressView("正在连接工作站…") }
                if !status.isEmpty { Text(status).foregroundColor(.secondary) }
                ForEach(cards.indices, id: \.self) { index in
                    let card = cards[index]
                    Section {
                        if !card.body.isEmpty { Text(card.body).textSelection(.enabled) }
                        ForEach(card.actions) { action in
                            Button(action.label) {
                                if action.op.hasPrefix("go/") {
                                    load(String(action.op.dropFirst(3)))
                                } else if action.confirm.isEmpty && action.hint.isEmpty {
                                    load(page, action.op)
                                } else {
                                    draft = ""
                                    selection = action
                                }
                            }
                        }
                    } header: { Text(card.title).textCase(nil) }
                }
            }
            .id(page)
            .navigationTitle("科研工作台").navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("工作台") { load("home") }
                }
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button("刷新") { load(page) }
                    Button("关闭") { dismiss() }
                }
            }
            .disabled(pending)
            .onAppear { if version < 0 { load("home") } }
            .onChange(of: pulse?.version) { _ in refreshIfNeeded() }
            .onChange(of: pulse?.due) { _ in refreshIfNeeded() }
            .onChange(of: selection?.id) { _ in refreshIfNeeded() }
            .sheet(item: $selection) { action in
                NavigationStack {
                    Form {
                        if !action.hint.isEmpty {
                            TextField(action.hint, text: $draft, axis: .vertical)
                        }
                        if !action.confirm.isEmpty { Text(action.confirm) }
                    }
                    .navigationTitle(action.label).navigationBarTitleDisplayMode(.inline)
                    .toolbar {
                        ToolbarItem(placement: .cancellationAction) {
                            Button("取消") { selection = nil }
                        }
                        ToolbarItem(placement: .confirmationAction) {
                            Button("确认") {
                                let value = draft
                                selection = nil
                                load(page, action.op, value)
                            }.disabled(!action.hint.isEmpty && draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                        }
                    }
                }
            }
        }
    }

    func refreshIfNeeded() {
        guard let value = pulse, version >= 0, !pending, selection == nil,
              page != "island", value.version >= version else { return }
        if value.version > version || value.due != due { load(page) }
    }

    func load(_ next: String, _ op: String = "", _ text: String = "") {
        guard !pending else { return }
        pending = true
        status = ""
        Task { @MainActor in
            defer { pending = false }
            do {
                let result = try await client.post("desk", [
                    "page":next, "op":op, "version":String(version), "text":text
                ])
                guard let items = result.cards, let revision = result.version else {
                    throw Failure("请使用 0.5.1 工作站")
                }
                cards = items
                version = revision
                due = result.due ?? 0
                page = next
            } catch { status = error.localizedDescription + " · 请刷新核对" }
        }
    }
}

private final class DirectTransport: NSObject, URLSessionTaskDelegate {
    func urlSession(_ session: URLSession, task: URLSessionTask,
                    willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest,
                    completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}

private struct DirectChat: View {
    @Environment(\.dismiss) private var dismiss
    @State private var platform = 0
    @State private var key = ""
    @State private var input = ""
    @State private var log: [String] = []
    @State private var busy = false
    @State private var status = ""

    var body: some View {
        NavigationStack {
            VStack(spacing: 12) {
                if log.isEmpty {
                    Picker("平台", selection: $platform) {
                        Text("OpenAI").tag(0)
                        Text("千问 · 北京").tag(1)
                    }.pickerStyle(.segmented).disabled(busy)
                        .onChange(of: platform) { _ in key = ""; status = "" }
                    SecureField("个人 API Key", text: $key)
                        .textInputAutocapitalization(.never).autocorrectionDisabled().disabled(busy)
                        .textFieldStyle(.roundedBorder)
                    Text("直接发送给所选平台，按 API 计费。ChatGPT 订阅请通过电脑登录 Codex。随附最近 6 轮，退出后清空对话和密钥。")
                        .font(.footnote).foregroundColor(.secondary)
                }
                ScrollViewReader { proxy in
                    ScrollView {
                        LazyVStack(alignment: .leading, spacing: 16) {
                            ForEach(log.indices, id: \.self) { index in
                                Text(log[index]).textSelection(.enabled)
                                    .foregroundColor(index % 2 == 0 ? .indigo : .primary).id(index)
                            }
                        }.frame(maxWidth: .infinity, alignment: .leading)
                    }.onChange(of: log.count) { n in proxy.scrollTo(n-1, anchor: .bottom) }
                }
                if busy { ProgressView("等待回复…") }
                Text(status).font(.footnote)
                HStack {
                    TextField("输入消息…", text: $input, axis: .vertical).lineLimit(1...5)
                        .textFieldStyle(.roundedBorder).disabled(busy)
                    Button("发送") { Task { await send() } }
                        .disabled(busy || key.isEmpty || input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                }
            }
            .padding()
            .navigationTitle(platform == 0 ? "GPT-5 mini" : "qwen-plus")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { Button("退出对话") { dismiss() } }
        }
    }

    @MainActor func send() async {
        guard !busy else { return }
        let token = key.trimmingCharacters(in: .whitespacesAndNewlines)
        guard (8...1024).contains(token.utf8.count), token.utf8.allSatisfy({ (33...126).contains($0) }), input.count <= 8000 else {
            status = "请检查密钥和消息长度（最多 8000 字）"
            return
        }
        busy = true
        status = ""
        let service = platform == 0 ? "https://api.openai.com/v1" : "https://dashscope.aliyuncs.com/compatible-mode/v1"
        var request = URLRequest(url: URL(string: service + "/chat/completions")!, timeoutInterval: 150)
        request.httpMethod = "POST"
        request.setValue("Bearer " + token, forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        let messages = (Array(log.suffix(12)) + [input]).enumerated().map { index, text in
            ["role":index % 2 == 0 ? "user":"assistant", "content":text]
        }
        let session = URLSession(configuration: .ephemeral, delegate: DirectTransport(), delegateQueue: nil)
        defer { session.invalidateAndCancel(); busy = false }
        do {
            let payload: [String:Any] = ["model":platform == 0 ? "gpt-5-mini":"qwen-plus","messages":messages]
            request.httpBody = try JSONSerialization.data(withJSONObject: payload)
            let (data, response) = try await session.data(for: request)
            guard (response as? HTTPURLResponse)?.statusCode == 200, data.count <= 2_000_000,
                  let result = try JSONSerialization.jsonObject(with: data) as? [String:Any],
                  let choices = result["choices"] as? [[String:Any]],
                  let message = choices.first?["message"] as? [String:Any],
                  let answer = message["content"] as? String, !answer.isEmpty else { throw Failure("无回复") }
            log.append(contentsOf:[input,answer])
            input = ""
        } catch { status = "未确认回复，请检查网络、密钥和额度。未自动重发。" }
    }
}
