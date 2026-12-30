import AppKit
import Photos
import Vision

struct Asset: Codable {
    let id: String, date: Date, width: Int, height: Int
    let favorite: Bool, screenshot: Bool
    var labels: [String] = []
    var hash: UInt64 = 0
}

func die(_ message: String) -> Never { print(message); exit(1) }

// Keeper first: favourite, then most pixels, then oldest.
func better(_ a: Asset, _ b: Asset) -> Bool {
    if a.favorite != b.favorite { return a.favorite }
    if a.width * a.height != b.width * b.height { return a.width * a.height > b.width * b.height }
    return a.date < b.date
}

// Candidates share a hash or were shot within 10s; `same` confirms. Each member is checked
// against the group's first picture, so groups can't chain A~B~C into unrelated shots.
func group(_ assets: [Asset], same: (Asset, Asset) -> Bool) -> [[Asset]] {
    var groups: [[Asset]] = [], byHash: [UInt64: [Int]] = [:], recent: [Int] = []
    for a in assets.sorted(by: { $0.date < $1.date }) {
        recent.removeAll { a.date.timeIntervalSince(groups[$0].last!.date) > 10 }
        if let i = ((byHash[a.hash] ?? []) + recent).first(where: { same(groups[$0][0], a) }) {
            groups[i].append(a)
        } else {
            byHash[a.hash, default: []].append(groups.count)
            recent.append(groups.count)
            groups.append([a])
        }
    }
    return groups.filter { $0.count > 1 }.map { $0.sorted(by: better) }
}

func image(_ asset: PHAsset, _ side: CGFloat) -> CGImage? {
    let options = PHImageRequestOptions()
    options.isSynchronous = true
    options.isNetworkAccessAllowed = true
    options.deliveryMode = .highQualityFormat
    var result: CGImage?
    PHImageManager.default().requestImage(for: asset, targetSize: CGSize(width: side, height: side),
                                          contentMode: .aspectFit, options: options) { img, _ in
        result = img?.cgImage(forProposedRect: nil, context: nil, hints: nil)
    }
    return result
}

func dHash(_ img: CGImage) -> UInt64 {
    var px = [UInt8](repeating: 0, count: 72)
    px.withUnsafeMutableBytes {
        CGContext(data: $0.baseAddress, width: 9, height: 8, bitsPerComponent: 8, bytesPerRow: 9,
                  space: CGColorSpaceCreateDeviceGray(), bitmapInfo: 0)!
            .draw(img, in: CGRect(x: 0, y: 0, width: 9, height: 8))
    }
    var h: UInt64 = 0
    for y in 0..<8 { for x in 0..<8 { h = h << 1 | (px[y * 9 + x] > px[y * 9 + x + 1] ? 1 : 0) } }
    return h
}

func fetch(_ ids: [String]) -> [String: PHAsset] {
    var found: [String: PHAsset] = [:]
    PHAsset.fetchAssets(withLocalIdentifiers: ids, options: nil).enumerateObjects { a, _, _ in found[a.localIdentifier] = a }
    let missing = ids.filter { found[$0] == nil }
    if !missing.isEmpty { die("Unknown ids, nothing done: \(missing)") }
    return found
}

func scan(_ out: URL, limit: Int) throws {
    let options = PHFetchOptions()
    options.sortDescriptors = [NSSortDescriptor(key: "creationDate", ascending: false)]
    options.fetchLimit = limit
    let result = PHAsset.fetchAssets(with: .image, options: options)
    var assets: [Asset] = [], skipped = 0
    for i in 0..<result.count {
        autoreleasepool {
            let p = result.object(at: i)
            guard let img = image(p, 300) else { skipped += 1; return }
            var a = Asset(id: p.localIdentifier, date: p.creationDate ?? .distantPast,
                          width: p.pixelWidth, height: p.pixelHeight, favorite: p.isFavorite,
                          screenshot: p.mediaSubtypes.contains(.photoScreenshot))
            a.hash = dHash(img)
            let classify = VNClassifyImageRequest()
            try? VNImageRequestHandler(cgImage: img).perform([classify])
            a.labels = (classify.results ?? []).filter { $0.confidence > 0.3 }.prefix(3).map(\.identifier)
            assets.append(a)
        }
    }

    var prints: [String: VNFeaturePrintObservation] = [:]
    func featurePrint(_ id: String) -> VNFeaturePrintObservation? {
        if let p = prints[id] { return p }
        guard let p = fetch([id])[id], let img = image(p, 300) else { return nil }
        let request = VNGenerateImageFeaturePrintRequest()
        try? VNImageRequestHandler(cgImage: img).perform([request])
        prints[id] = request.results?.first
        return prints[id]
    }
    // ponytail: one fixed threshold; lower it if different shots get grouped.
    let groups = group(assets) { a, b in
        guard let x = featurePrint(a.id), let y = featurePrint(b.id) else { return false }
        var d: Float = 9
        try? x.computeDistance(&d, to: y)
        return d < 0.3
    }

    struct Report: Encodable { let assets: [Asset]; let groups: [[String]] }
    let encoder = JSONEncoder()
    encoder.dateEncodingStrategy = .iso8601
    let file = out.appendingPathComponent("scan.json")
    try encoder.encode(Report(assets: assets, groups: groups.map { $0.map(\.id) })).write(to: file)
    print("\(assets.count) photos, \(groups.count) duplicate groups, \(groups.reduce(0) { $0 + $1.count - 1 }) extras, \(skipped) unreadable")
    print(file.path)
}

func sheet(_ path: String, _ ids: [String]) throws {
    if ids.isEmpty || ids.count > 30 { die("sheet takes 1 to 30 ids") }
    let found = fetch(ids), cell: CGFloat = 320
    let cols = min(ids.count, 5), rows = (ids.count + cols - 1) / cols
    let ctx = CGContext(data: nil, width: cols * 320, height: rows * 320, bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    NSGraphicsContext.current = NSGraphicsContext(cgContext: ctx, flipped: false)
    for (i, id) in ids.enumerated() {
        let x = CGFloat(i % cols) * cell, y = CGFloat(rows - 1 - i / cols) * cell
        if let img = image(found[id]!, cell) {
            let s = min(cell / CGFloat(img.width), cell / CGFloat(img.height))
            ctx.draw(img, in: CGRect(x: x, y: y, width: CGFloat(img.width) * s, height: CGFloat(img.height) * s))
        }
        (" \(i + 1) " as NSString).draw(at: NSPoint(x: x + 4, y: y + 4), withAttributes: [
            .font: NSFont.boldSystemFont(ofSize: 22), .foregroundColor: NSColor.white, .backgroundColor: NSColor.black])
    }
    let jpeg = NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .jpeg, properties: [:])!
    try jpeg.write(to: URL(fileURLWithPath: path))
    print(path)
}

func apply(_ path: String) throws {
    struct Plan: Decodable { var delete: [String]?; var albums: [String: [String]]? }
    let plan = try JSONDecoder().decode(Plan.self, from: Data(contentsOf: URL(fileURLWithPath: path)))
    let doomed = plan.delete ?? [], albums = plan.albums ?? [:]
    let found = fetch(doomed + albums.values.flatMap { $0 })
    if doomed.contains(where: { found[$0]!.isFavorite }) { die("Plan deletes a favourite, nothing done") }

    for (name, ids) in albums {
        let options = PHFetchOptions()
        options.predicate = NSPredicate(format: "localizedTitle == %@", name)
        let existing = PHAssetCollection.fetchAssetCollections(with: .album, subtype: .albumRegular, options: options).firstObject
        try PHPhotoLibrary.shared().performChangesAndWait {
            let change = existing.flatMap { PHAssetCollectionChangeRequest(for: $0) }
                ?? PHAssetCollectionChangeRequest.creationRequestForAssetCollection(withTitle: name)
            change.addAssets(ids.map { found[$0]! } as NSArray)
        }
        print("\(name): \(ids.count) added")
    }
    if !doomed.isEmpty {
        // macOS asks the user to confirm; Cancel throws.
        try PHPhotoLibrary.shared().performChangesAndWait {
            PHAssetChangeRequest.deleteAssets(doomed.map { found[$0]! } as NSArray)
        }
        print("\(doomed.count) moved to Recently Deleted")
    }
}

func selftest() {
    func a(_ id: String, _ t: Double, hash: UInt64, width: Int = 10, fav: Bool = false) -> Asset {
        Asset(id: id, date: Date(timeIntervalSince1970: t), width: width, height: 10, favorite: fav, screenshot: false, hash: hash)
    }
    let all = [a("old", 0, hash: 1), a("big", 9999, hash: 1, width: 99), a("burst", 5, hash: 2), a("other", 50000, hash: 3)]
    precondition(group(all, same: { _, _ in true }).map { $0.map(\.id) } == [["big", "old", "burst"]])
    precondition(group(all, same: { _, _ in false }).isEmpty)
    precondition(better(a("f", 1, hash: 0, fav: true), a("b", 0, hash: 0, width: 99)))
}

let args = Array(CommandLine.arguments.dropFirst())
if args.count < 2 { die("usage: photos.sh scan [--limit N] | sheet OUT.jpg ID... | apply PLAN.json | selftest") }
let out = URL(fileURLWithPath: args[0])
if args[1] == "selftest" { selftest(); print("OK"); exit(0) }

let wait = DispatchSemaphore(value: 0)
var status = PHAuthorizationStatus.notDetermined
PHPhotoLibrary.requestAuthorization(for: .readWrite) { status = $0; wait.signal() }
wait.wait()
if status != .authorized { die("No Photos access. Allow PhotosCleanup in System Settings > Privacy & Security > Photos.") }

do {
    switch args[1] {
    case "scan": try scan(out, limit: args.count > 3 && args[2] == "--limit" ? Int(args[3]) ?? 0 : 0)
    case "sheet" where args.count > 2: try sheet(args[2], Array(args.dropFirst(3)))
    case "apply" where args.count > 2: try apply(args[2])
    default: die("Unknown command")
    }
    print("OK")
} catch {
    die("Failed: \(error.localizedDescription)")
}
