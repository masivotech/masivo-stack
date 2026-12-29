import SwiftUI

struct PayButton: View {
    let pay: () async -> Void

    var body: some View {
        Button("Pay now") {
            Task { await pay() }
        }
        .buttonStyle(.borderedProminent)
    }
}
