import StoreKit
import SwiftUI

/// The Pro sheet. Guideline 3.1.2 needs all of it: price, period, trial, renewal, Terms, Privacy, Restore.
struct PaywallView: View {
    @ObservedObject var store: ProStore
    let appName: String
    let features: [String]
    let privacyURL: URL
    @Environment(\.dismiss) private var dismiss

    private let termsURL = URL(string: "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/")!

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 24) {
                Text("\(appName) Pro").font(.largeTitle.bold())
                VStack(alignment: .leading, spacing: 12) {
                    ForEach(features, id: \.self) { Label($0, systemImage: "checkmark") }
                }
                VStack(spacing: 12) {
                    ForEach(store.products) { product in
                        Button { Task { await store.buy(product) } } label: {
                            VStack(spacing: 2) {
                                Text(store.trialAvailable ? "Try free for 3 days" : "Subscribe").font(.headline)
                                Text("\(store.trialAvailable ? "Then " : "")\(product.displayPrice) \(period(product))").font(.subheadline)
                            }
                            .frame(maxWidth: .infinity, minHeight: 48)
                        }
                        .buttonStyle(.borderedProminent)
                    }
                    if store.products.isEmpty && store.message == nil { ProgressView() }
                }
                .disabled(store.isBusy)
                if let message = store.message { Text(message).font(.callout).foregroundStyle(.secondary) }
                Text("Renews automatically until you cancel. Cancel any time in your Apple ID settings, at least a day before the trial or period ends.")
                    .font(.footnote).foregroundStyle(.secondary)
                HStack(spacing: 16) {
                    Button("Restore Purchases") { Task { await store.restore() } }
                    Link("Terms", destination: termsURL)
                    Link("Privacy", destination: privacyURL)
                }
                .font(.footnote)
                Button("Not now") { dismiss() }.frame(maxWidth: .infinity)
            }
            .padding(24)
        }
        .task { await store.load() }
        .onChange(of: store.isPro) { if $0 { dismiss() } }
    }

    private func period(_ product: Product) -> String {
        product.subscription?.subscriptionPeriod.unit == .year ? "a year" : "a month"
    }
}
