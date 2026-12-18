import StoreKit
import SwiftUI

/// Pro subscription: free download, 3-day trial, then monthly or yearly. From the `payment` skill.
/// Set the two constants per app. Works back to iOS 16 and macOS 13.
@MainActor
final class ProStore: ObservableObject {
    static let productIDs = ["BUNDLE_ID.pro.monthly", "BUNDLE_ID.pro.yearly"]
    /// First version that charges. Anyone who first downloaded an earlier one keeps everything.
    /// iOS compares CFBundleVersion, macOS CFBundleShortVersionString: that is what Apple records.
    #if os(macOS)
    static let paidFromBuild = "SET_ME"
    #else
    static let paidFromBuild = "SET_ME"
    #endif

    @Published private(set) var products: [Product] = []
    @Published private(set) var isPro = false
    @Published private(set) var trialAvailable = false
    @Published private(set) var isBusy = false
    @Published var message: String?

    private var updates: Task<Void, Never>?

    init() {
        updates = Task { [weak self] in
            for await result in StoreKit.Transaction.updates {
                if case .verified(let tx) = result { await tx.finish() }
                await self?.refresh()
            }
        }
        Task { await refresh() }
    }

    deinit { updates?.cancel() }

    func load() async {
        do {
            products = try await Product.products(for: Self.productIDs).sorted { $0.price < $1.price }
            trialAvailable = await products.first?.subscription?.isEligibleForIntroOffer ?? false
            message = products.isEmpty ? "The App Store has no plans to show right now." : nil
        } catch {
            message = error.localizedDescription
        }
    }

    func refresh() async {
        var pro = false
        for await result in StoreKit.Transaction.currentEntitlements {
            if case .verified(let tx) = result, Self.productIDs.contains(tx.productID), tx.revocationDate == nil { pro = true }
        }
        if !pro { pro = await Self.hadItBefore() }
        isPro = pro
    }

    func buy(_ product: Product) async {
        isBusy = true; defer { isBusy = false }
        message = nil
        do {
            switch try await product.purchase() {
            case .success(.verified(let tx)):
                await tx.finish()
                await refresh()
            case .success(.unverified): message = "Apple could not verify that purchase."
            case .pending: message = "Waiting for approval."
            case .userCancelled: break
            @unknown default: break
            }
        } catch {
            message = error.localizedDescription
        }
    }

    func restore() async {
        isBusy = true; defer { isBusy = false }
        do { try await AppStore.sync() } catch { message = error.localizedDescription; return }
        await refresh()
        message = isPro ? nil : "No purchase found for this Apple ID."
    }

    /// Production only: sandbox and App Review report "1.0" for everyone, which would hide the paywall from the reviewer.
    private static func hadItBefore() async -> Bool {
        guard case .verified(let app)? = try? await AppTransaction.shared, app.environment == .production else { return false }
        return app.originalAppVersion.compare(paidFromBuild, options: .numeric) == .orderedAscending
    }
}
