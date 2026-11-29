// usage: shot <url> <outprefix> <width> <height> <dark 0|1> <maxShots> [mobileUA 0|1]
import Cocoa
import WebKit

let a = CommandLine.arguments
let url = URL(string: a[1])!, out = a[2]
let w = CGFloat(Double(a[3])!), h = CGFloat(Double(a[4])!)
let dark = a[5] == "1", maxShots = Int(a[6])!, mobile = a.count > 7 && a[7] == "1"

let app = NSApplication.shared
app.setActivationPolicy(.prohibited)

class D: NSObject, WKNavigationDelegate {
  var web: WKWebView!
  var win: NSWindow!
  var total: CGFloat = 0
  func start() {
    let cfg = WKWebViewConfiguration(); cfg.websiteDataStore = .nonPersistent()
    web = WKWebView(frame: NSRect(x: 0, y: 0, width: w, height: h), configuration: cfg)
    let sel = NSSelectorFromString("_setWindowOcclusionDetectionEnabled:")
    if web.responds(to: sel) {
      typealias F = @convention(c) (AnyObject, Selector, Bool) -> Void
      let f = unsafeBitCast(web.method(for: sel), to: F.self); f(web, sel, false)
    }
    if mobile { web.customUserAgent = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" }
    web.appearance = NSAppearance(named: dark ? .darkAqua : .aqua)
    win = NSWindow(contentRect: NSRect(x: -10000, y: -10000, width: w, height: h), styleMask: [.borderless], backing: .buffered, defer: false)
    win.appearance = web.appearance
    win.contentView = web
    win.orderBack(nil)
    web.navigationDelegate = self
    web.load(URLRequest(url: url))
  }
  func webView(_ v: WKWebView, didFinish n: WKNavigation!) {
    DispatchQueue.main.asyncAfter(deadline: .now() + 2.0) {
      v.evaluateJavaScript("document.documentElement.scrollHeight") { r, _ in
        self.total = CGFloat((r as? NSNumber)?.doubleValue ?? Double(h))
        self.shot(0)
      }
    }
  }
  func shot(_ i: Int) {
    let y = CGFloat(i) * h * 0.9
    if i >= maxShots || (i > 0 && y >= total - h * 0.3) { print("total \(Int(total))"); exit(0) }
    web.evaluateJavaScript("document.documentElement.style.scrollBehavior='auto';window.scrollTo(0,\(y))") { _, _ in
      DispatchQueue.main.asyncAfter(deadline: .now() + 1.2) {
        self.web.takeSnapshot(with: nil) { img, _ in
          if let img = img, let t = img.tiffRepresentation, let b = NSBitmapImageRep(data: t),
             let png = b.representation(using: .png, properties: [:]) {
            try? png.write(to: URL(fileURLWithPath: "\(out)-\(i).png"))
          }
          self.shot(i + 1)
        }
      }
    }
  }
}
let d = D()
d.start()
DispatchQueue.main.asyncAfter(deadline: .now() + 90) { print("timeout"); exit(1) }
app.run()
