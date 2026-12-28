import AVFoundation
import UIKit
import WebKit

/// The website of Ouverture as an app: every file is in the bundle, so it works without a network.
@main
final class App: UIResponder, UIApplicationDelegate {
    var window: UIWindow?

    func application(_ application: UIApplication, didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        try? AVAudioSession.sharedInstance().setCategory(.ambient)      // quiet when the phone is, and music keeps playing
        window = UIWindow(frame: UIScreen.main.bounds)
        window?.rootViewController = Screen()
        window?.makeKeyAndVisible()
        return true
    }
}

/// Serves the folder "web" of the bundle as ouverture://app/. A page opened from a file could not load its modules, data and engine.
final class Files: NSObject, WKURLSchemeHandler {
    static let start = URL(string: "ouverture://app/index.html")!
    static let types = ["html": "text/html", "js": "text/javascript", "css": "text/css", "json": "application/json", "svg": "image/svg+xml", "wasm": "application/wasm",
                        "wav": "audio/wav", "mp3": "audio/mpeg", "ogg": "audio/ogg", "png": "image/png", "webp": "image/webp", "woff2": "font/woff2", "txt": "text/plain; charset=utf-8", "md": "text/plain; charset=utf-8"]
    let root = Bundle.main.resourceURL!.appendingPathComponent("web").standardizedFileURL

    func webView(_ view: WKWebView, start task: WKURLSchemeTask) {
        guard let url = task.request.url else { return }
        let file = root.appendingPathComponent(url.path).standardizedFileURL
        let data = file.path.hasPrefix(root.path + "/") ? try? Data(contentsOf: file, options: .mappedIfSafe) : nil
        let type = Files.types[file.pathExtension.lowercased()] ?? "application/octet-stream"
        let head = ["Content-Type": type, "Content-Length": "\(data?.count ?? 0)", "Cache-Control": "no-cache"]
        task.didReceive(HTTPURLResponse(url: url, statusCode: data == nil ? 404 : 200, httpVersion: "HTTP/1.1", headerFields: head)!)
        task.didReceive(data ?? Data())
        task.didFinish()
    }

    func webView(_ view: WKWebView, stop task: WKURLSchemeTask) {}
}

final class Screen: UIViewController, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler {
    private var web: WKWebView!
    private var watch: NSKeyValueObservation?
    private var dark = false

    override func viewDidLoad() {
        super.viewDidLoad()
        let setup = WKWebViewConfiguration()
        setup.setURLSchemeHandler(Files(), forURLScheme: "ouverture")
        setup.mediaTypesRequiringUserActionForPlayback = []
        setup.allowsInlineMediaPlayback = true
        setup.userContentController.add(self, name: "copy")
        setup.userContentController.addUserScript(WKUserScript(source: """
            document.addEventListener('DOMContentLoaded', () => document.querySelector('meta[name=viewport]').content += ', maximum-scale=1');
            Object.defineProperty(navigator, 'clipboard', { value: { writeText: async t => { webkit.messageHandlers.copy.postMessage(String(t)); } } });
            """, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        web = WKWebView(frame: .zero, configuration: setup)
        web.navigationDelegate = self
        web.uiDelegate = self
        web.allowsBackForwardNavigationGestures = true
        web.scrollView.contentInsetAdjustmentBehavior = .never
        web.isOpaque = false
        web.backgroundColor = .clear
        view.backgroundColor = .systemBackground
        view.addSubview(web)
        web.translatesAutoresizingMaskIntoConstraints = false
        let safe = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([web.topAnchor.constraint(equalTo: safe.topAnchor), web.bottomAnchor.constraint(equalTo: view.bottomAnchor),
                                     web.leadingAnchor.constraint(equalTo: safe.leadingAnchor), web.trailingAnchor.constraint(equalTo: safe.trailingAnchor)])
        // The strip behind the clock takes the colour of the page.
        watch = web.observe(\.underPageBackgroundColor, options: [.new]) { [weak self] web, _ in self?.tint(web.underPageBackgroundColor) }
        web.load(URLRequest(url: Files.start))
    }

    private func tint(_ colour: UIColor) {
        var r: CGFloat = 0, g: CGFloat = 0, b: CGFloat = 0, a: CGFloat = 0
        guard colour.getRed(&r, green: &g, blue: &b, alpha: &a), a > 0.5 else { return }
        view.backgroundColor = colour
        dark = 0.3 * r + 0.59 * g + 0.11 * b < 0.5
        setNeedsStatusBarAppearanceUpdate()
    }

    override var preferredStatusBarStyle: UIStatusBarStyle { dark ? .lightContent : .darkContent }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        UIPasteboard.general.string = message.body as? String
    }

    /// Links to other sites open in the browser.
    func webView(_ view: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url, url.scheme != "ouverture", url.scheme != "about" else { return decisionHandler(.allow) }
        if url.scheme == "https" { UIApplication.shared.open(url) }
        decisionHandler(.cancel)
    }

    func webView(_ view: WKWebView, createWebViewWith setup: WKWebViewConfiguration, for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = action.request.url {
            if url.scheme == "ouverture" { view.load(URLRequest(url: url)) } else if url.scheme == "https" { UIApplication.shared.open(url) }
        }
        return nil
    }

    /// iOS may end the page's process to save memory while the app is in the background.
    func webViewWebContentProcessDidTerminate(_ view: WKWebView) { view.reload() }

    func webView(_ view: WKWebView, didFinish navigation: WKNavigation!) {
        #if DEBUG
        guard ProcessInfo.processInfo.arguments.contains("-selftest") else { return }
        view.callAsyncJavaScript(Screen.test, in: nil, in: .page) { result in
            switch result {
            case .success(let value): print("SELFTEST \(value ?? "nothing")")
            case .failure(let error): print("SELFTEST failed: \(error) \((error as NSError).userInfo)")
            }
        }
        #endif
    }

    #if DEBUG
    /// The page shows its screens, the data can be read, results are kept, and Stockfish finds a mate in one.
    static let test = """
        const wait = ms => new Promise(r => setTimeout(r, ms)), out = [];
        for (let i = 0; i < 80 && document.querySelector('main .load'); i++) await wait(250);
        out.push('page ' + !document.querySelector('main .load'), 'headings ' + document.querySelectorAll('h1,h2').length);
        out.push('book ' + Object.keys(await (await fetch('data/book.json')).json()).length);
        localStorage.setItem('selftest', '1'); out.push('storage ' + localStorage.getItem('selftest')); localStorage.removeItem('selftest');
        out.push('sound ' + (await (await fetch('sounds/wood/move.wav')).arrayBuffer()).byteLength);
        out.push('wasm ' + await new Promise(done => {
            const w = new Worker('engine/stockfish-lite-single.js');
            w.onerror = e => done('error ' + e.message); setTimeout(() => done('timeout'), 20000);
            w.onmessage = e => { const t = String(e.data); if (t === 'uciok') { w.postMessage('position fen 6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1'); w.postMessage('go depth 8'); } else if (t.startsWith('bestmove')) done(t.split(' ')[1]); };
            w.postMessage('uci');
        }));
        return out.join(', ');
        """
    #endif
}
