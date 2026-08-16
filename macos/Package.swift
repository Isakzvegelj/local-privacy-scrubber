// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "PrivaDesktop",
    platforms: [.macOS(.v13)],
    products: [
        .executable(name: "PrivaDesktop", targets: ["PrivaDesktop"])
    ],
    targets: [
        .executableTarget(name: "PrivaDesktop")
    ]
)
