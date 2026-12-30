import Foundation
import WebKit

let url = URL(fileURLWithPath: CommandLine.arguments[1])
let rules = try String(contentsOf: url, encoding: .utf8)
let storeURL = FileManager.default.temporaryDirectory.appendingPathComponent("rule-check-\(UUID().uuidString)")
try FileManager.default.createDirectory(at: storeURL, withIntermediateDirectories: true)
guard let store = WKContentRuleListStore(url: storeURL) else {
    fputs("Unable to create isolated rule store\n", stderr)
    exit(1)
}
var done = false
store.compileContentRuleList(
    forIdentifier: "sidle-filter-probe",
    encodedContentRuleList: rules
) { list, error in
    if let error {
        fputs("Compilation failed: \(error)\n", stderr)
        exit(1)
    }
    guard list != nil else {
        fputs("Compilation returned no rule list\n", stderr)
        exit(1)
    }
    print("Compilation succeeded")
    done = true
}
while !done {
    RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.1))
}
