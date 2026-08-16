import AppKit
import SwiftUI

@main
struct PrivaDesktopApp: App {
    var body: some Scene {
        WindowGroup("Priva") {
            ContentView()
                .frame(minWidth: 860, minHeight: 620)
        }
        .windowResizability(.contentSize)
    }
}

struct ContentView: View {
    @State private var sourceText = ""
    @State private var scrubbedText = ""
    @State private var status = "Ready. Paste text or open a PDF/text file."
    @State private var isWorking = false

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                VStack(alignment: .leading, spacing: 3) {
                    Text("Priva").font(.largeTitle.bold())
                    Text("Protect sensitive documents before they reach AI.")
                        .foregroundStyle(.secondary)
                }
                Spacer()
                Button("Open PDF or text file…", action: openFile)
                    .disabled(isWorking)
            }

            HStack(spacing: 16) {
                documentPanel(title: "Source", text: $sourceText, placeholder: "Paste text here, or open a file…")
                documentPanel(title: "Scrubbed output", text: $scrubbedText, placeholder: "Your reviewed output will appear here…")
            }

            Label {
                Text("Important: review Priva's output before sharing. Automated detection can create false redactions and can miss sensitive information.")
            } icon: {
                Image(systemName: "exclamationmark.triangle.fill")
            }
            .font(.footnote)
            .foregroundStyle(.orange)

            HStack {
                Text(status)
                    .font(.callout)
                    .foregroundStyle(.secondary)
                    .lineLimit(2)
                Spacer()
                Button("Clear") {
                    sourceText = ""
                    scrubbedText = ""
                    status = "Ready. Paste text or open a PDF/text file."
                }
                .disabled(isWorking)
                Button("Scrub locally", action: scrubPastedText)
                    .buttonStyle(.borderedProminent)
                    .disabled(isWorking || sourceText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
            }
        }
        .padding(24)
    }

    @ViewBuilder
    private func documentPanel(title: String, text: Binding<String>, placeholder: String) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(title).font(.headline)
            ZStack(alignment: .topLeading) {
                TextEditor(text: text)
                    .font(.body.monospaced())
                    .padding(6)
                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(.quaternary))
                if text.wrappedValue.isEmpty {
                    Text(placeholder)
                        .foregroundStyle(.tertiary)
                        .padding(13)
                        .allowsHitTesting(false)
                }
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private func openFile() {
        let panel = NSOpenPanel()
        panel.allowedContentTypes = [.pdf, .plainText, .data]
        panel.allowsMultipleSelection = false
        guard panel.runModal() == .OK, let url = panel.url else { return }
        isWorking = true
        status = "Reading and scrubbing locally…"
        runCLI(arguments: [url.path, "--no-model", "--stdout"]) { output, error, code in
            DispatchQueue.main.async {
                isWorking = false
                if code == 0 {
                    scrubbedText = output
                    status = "Done. Review the output before sharing it."
                } else {
                    status = error.isEmpty ? "Scrubbing failed (exit code \(code))." : error
                }
            }
        }
    }

    private func scrubPastedText() {
        let input = sourceText
        isWorking = true
        status = "Scrubbing locally…"
        runCLI(arguments: ["--stdin", "--no-model", "--stdout"], stdin: input) { output, error, code in
            DispatchQueue.main.async {
                isWorking = false
                if code == 0 {
                    scrubbedText = output
                    status = "Done. Review the output before sharing it."
                } else {
                    status = error.isEmpty ? "Scrubbing failed (exit code \(code))." : error
                }
            }
        }
    }

    private func runCLI(arguments: [String], stdin: String? = nil, completion: @escaping (String, String, Int32) -> Void) {
        DispatchQueue.global(qos: .userInitiated).async {
            let process = Process()
            let inputPipe = Pipe()
            let outputPipe = Pipe()
            let errorPipe = Pipe()
            let (executable, prefixArguments) = cliCommand()
            process.executableURL = URL(fileURLWithPath: executable)
            process.arguments = prefixArguments + arguments
            process.standardInput = inputPipe
            process.standardOutput = outputPipe
            process.standardError = errorPipe
            do {
                try process.run()
                if let stdin {
                    inputPipe.fileHandleForWriting.write(stdin.data(using: .utf8) ?? Data())
                }
                inputPipe.fileHandleForWriting.closeFile()
                process.waitUntilExit()
                let output = String(data: outputPipe.fileHandleForReading.readDataToEndOfFile(), encoding: .utf8) ?? ""
                let error = String(data: errorPipe.fileHandleForReading.readDataToEndOfFile(), encoding: .utf8) ?? ""
                completion(output, error, process.terminationStatus)
            } catch {
                completion("", "Priva CLI not found. Install the CLI first or add it to PATH.\n\(error.localizedDescription)", 127)
            }
        }
    }

    private func cliCommand() -> (String, [String]) {
        let environment = ProcessInfo.processInfo.environment
        let candidates = [
            environment["PRIVA_CLI_PATH"],
            "/opt/homebrew/bin/local-privacy-scrubber",
            "/usr/local/bin/local-privacy-scrubber",
            "\(NSHomeDirectory())/.local/bin/local-privacy-scrubber"
        ].compactMap { $0 }
        if let path = candidates.first(where: { FileManager.default.isExecutableFile(atPath: $0) }) {
            return (path, [])
        }
        return ("/usr/bin/env", ["local-privacy-scrubber"])
    }
}
