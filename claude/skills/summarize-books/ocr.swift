// OCR page photos with Apple's Vision. Run through ocr.sh, not by hand.
// Loops are plain on purpose: DispatchQueue.concurrentPerform deadlocks Vision. ocr.sh runs several processes instead.
import Foundation
import ImageIO
import Vision
// usage: ocr <outdir> <photo>... (paths relative to the books folder). Keeps the rotation with the most common English words.
let a = CommandLine.arguments; let root = a[1]
let re = try! NSRegularExpression(pattern: "\\b(the|and|to|of|a|is|in|that|for|it|with|as)\\b", options: .caseInsensitive)
for i in 0..<(a.count-2) { autoreleasepool {
  let f = a[i+2]
  let rel = f.hasPrefix("./") ? String(f.dropFirst(2)) : f
  let out = URL(fileURLWithPath: root).appendingPathComponent(rel).deletingPathExtension().appendingPathExtension("txt")
  if FileManager.default.fileExists(atPath: out.path) { return }  // resume
  guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: f) as CFURL, nil),
        let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { print("FAIL \(rel)"); return }
  let p = CGImageSourceCopyPropertiesAtIndex(src, 0, nil) as? [CFString: Any]
  let base = CGImagePropertyOrientation(rawValue: (p?[kCGImagePropertyOrientation] as? UInt32) ?? 1) ?? .up
  var best = (-1, "", Float(0))
  for o in [base] + [.up, .right, .down, .left].filter({ $0 != base }) {
    let r = VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.usesLanguageCorrection = true
    try? VNImageRequestHandler(cgImage: img, orientation: o).perform([r])
    let obs = r.results ?? []
    let t = obs.compactMap { $0.topCandidates(1).first }
    let s = t.map(\.string).joined(separator: "\n")
    let n = re.numberOfMatches(in: s, range: NSRange(s.startIndex..., in: s))
    let tall = obs.filter { $0.boundingBox.width * Double(img.width) < $0.boundingBox.height * Double(img.height) }.count
    let c = t.isEmpty ? 0 : t.map(\.confidence).reduce(0,+)/Float(t.count)
    if n > best.0 { best = (n, s, c) }
    if n > 60 && c > 0.5 && tall * 3 < obs.count { break }
  }
  try? FileManager.default.createDirectory(at: out.deletingLastPathComponent(), withIntermediateDirectories: true)
  try? best.1.write(to: out, atomically: true, encoding: .utf8)
  print("\(best.0)\t\(best.2)\t\(rel)"); fflush(stdout)
}}
