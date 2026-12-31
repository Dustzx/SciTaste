// swift-tools-version: 5.9
import PackageDescription
let package = Package(name: "SciTaste", platforms: [.iOS(.v16), .macOS(.v13)], targets: [
    .target(name: "SciTaste", path: "Core"),
    .testTarget(name: "CoreTests", dependencies: ["SciTaste"], path: "Tests")
])
