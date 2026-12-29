import SwiftUI

struct PayButton: View {
    let pay: () async -> Void
    @State private var isPaying = false

    var body: some View {
        Button {
            Task {
                isPaying = true
                await pay()
                isPaying = false
            }
        } label: {
            if isPaying {
                ProgressView()
            } else {
                Text("Pay now")
            }
        }
        .buttonStyle(.borderedProminent)
        .disabled(isPaying)
    }
}
