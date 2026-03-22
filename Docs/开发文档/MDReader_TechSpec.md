# MDReader - 技术架构文档

## 系统架构图

```
┌─────────────────────────────────────────────────────────┐
│                      UI Layer (SwiftUI)                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │ FileBrowser │  │   Editor    │  │   Preview   │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                    Core Logic Layer                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │  Document   │  │   Parser    │  │  Highlight  │      │
│  │  Manager    │  │ (libcmark)  │  │   Engine    │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
│  ┌─────────────┐  ┌─────────────┐                       │
│  │  AutoSaver  │  │   Cache     │                       │
│  │  (Debounce) │  │  (NSCache)  │                       │
│  └─────────────┘  └─────────────┘                       │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                    Data Layer                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │  File       │  │  User       │  │   Recent    │      │
│  │  System     │  │  Settings   │  │   Files     │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
└─────────────────────────────────────────────────────────┘
```

---

## 核心模块实现

### 1. MarkdownParser.swift

```swift
import libcmark_sys

final class MarkdownParser {
    static let shared = MarkdownParser()
    
    // 解析 Markdown 为 HTML
    func parse(_ markdown: String) -> String {
        let cString = markdown.cString(using: .utf8)!
        let html = cmark_markdown_to_html(cString, strlen(cString), 0)
        return String(cString: html!, encoding: .utf8) ?? markdown
    }
    
    // 提取文档结构（用于大纲）
    func extractStructure(_ markdown: String) -> [Heading] {
        // 使用 libcmark 的 AST 遍历
        // 返回所有标题层级
    }
}
```

### 2. SyntaxHighlighter.swift

```swift
import UIKit

final class SyntaxHighlighter {
    private let patterns: [String: NSAttributedString.Key] = [
        // 标题
        #"^#{1,6}\s.+"#: .foregroundColor(.systemBlue),
        // 代码块
        #"```[\s\S]*?```"#: .foregroundColor(.systemGreen),
        // 行内代码
        #"`[^`]+`"#: .foregroundColor(.systemOrange),
        // 链接
        #"\[.+\]\(.+\)"#: .foregroundColor(.systemPurple),
        // 列表
        #"^[\-\*\+]\s.+"#: .foregroundColor(.label),
    ]
    
    func highlight(_ text: String) -> NSAttributedString {
        let attributed = NSMutableAttributedString(string: text)
        attributed.addAttribute(.font, value: UIFont.monospacedSystemFont(ofSize: 14), range: NSRange(0..<text.count))
        
        for (pattern, attribute) in patterns {
            let regex = try! NSRegularExpression(pattern: pattern, options: .anchorsMatchLines)
            let matches = regex.matches(in: text, range: NSRange(0..<text.count))
            for match in matches {
                attributed.addAttribute(attribute, value: colorForPattern(pattern), range: match.range)
            }
        }
        
        return attributed
    }
}
```

### 3. AutoSaver.swift

```swift
import Foundation

final class AutoSaver {
    static let shared = AutoSaver()
    private var debounceTimers: [URL: Timer] = [:]
    private let queue = DispatchQueue(label: "com.mdreader.autosave", qos: .utility)
    
    func scheduleSave(content: String, to url: URL) {
        // 取消之前的定时器
        debounceTimers[url]?.invalidate()
        
        // 创建新定时器 (1 秒防抖)
        let timer = Timer.scheduledTimer(withTimeInterval: 1.0, repeats: false) { [weak self] _ in
            self?.performSave(content: content, to: url)
        }
        debounceTimers[url] = timer
    }
    
    private func performSave(content: String, to url: URL) {
        queue.async {
            do {
                try content.write(to: url, atomically: true, encoding: .utf8)
                print("✅ Saved: \(url.lastPathComponent)")
            } catch {
                print("❌ Save failed: \(error)")
            }
        }
    }
    
    func saveImmediately(content: String, to url: URL) {
        debounceTimers[url]?.invalidate()
        performSave(content: content, to: url)
    }
}
```

### 4. DocumentManager.swift

```swift
import UIKit

final class DocumentManager {
    static let shared = DocumentManager()
    
    // 快速预览 (只读前 10KB)
    func quickPreview(url: URL) -> String {
        guard let handle = try? FileHandle(forReadingFrom: url) else { return "" }
        defer { try? handle.close() }
        let data = handle.readData(ofLength: 10240)
        return String(data: data, encoding: .utf8) ?? ""
    }
    
    // 完整加载
    func load(url: URL, completion: @escaping (Result<String, Error>) -> Void) {
        DispatchQueue.global(qos: .userInitiated).async {
            do {
                let content = try String(contentsOf: url, encoding: .utf8)
                DispatchQueue.main.async {
                    completion(.success(content))
                }
            } catch {
                DispatchQueue.main.async {
                    completion(.failure(error))
                }
            }
        }
    }
    
    // 保存
    func save(content: String, to url: URL) throws {
        try content.write(to: url, atomically: true, encoding: .utf8)
    }
    
    // 获取最近文件
    func recentFiles(limit: Int = 20) -> [URL] {
        // 从 UserDefaults 读取
    }
}
```

---

## 性能基准测试

### 测试场景

```swift
// 1. 启动时间
func testColdLaunch() {
    // 目标：< 500ms
}

// 2. 打开 1MB 文件
func testOpenLargeFile() {
    // 目标：< 200ms
}

// 3. 输入延迟
func testInputLatency() {
    // 目标：< 16ms (60fps)
}

// 4. 保存延迟
func testSaveLatency() {
    // 目标：< 50ms
}
```

### 预期性能数据

| 操作 | 目标 | 可接受 |
|------|------|--------|
| 冷启动 | 300ms | 500ms |
| 打开 100KB | 50ms | 100ms |
| 打开 1MB | 150ms | 300ms |
| 输入延迟 | 8ms | 16ms |
| 保存 100KB | 20ms | 50ms |

---

## 依赖管理 (Package.swift)

```swift
// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "MDReader",
    platforms: [.iOS(.v16), .macOS(.v13)],
    products: [.library(name: "MDReader", targets: ["MDReader"])],
    dependencies: [
        .package(url: "https://github.com/lorentey/SwiftMarkdown", from: "1.0.0"),
        // 或使用 libcmark-sys
    ],
    targets: [
        .target(name: "MDReader", dependencies: ["SwiftMarkdown"]),
        .testTarget(name: "MDReaderTests", dependencies: ["MDReader"]),
    ]
)
```

---

## 安全与隐私

```
✅ 所有文件存储在本地
✅ 不联网、不上传数据
✅ 不集成分析 SDK
✅ 不请求不必要权限
✅ 支持 FaceID/TouchID 锁定 (可选)
```

---

## 后续扩展接口

```swift
// 插件系统预留接口
protocol MDReaderPlugin {
    func onDocumentOpen(_ url: URL)
    func onDocumentSave(_ url: URL, content: String)
    func renderCustomBlock(_ block: String) -> String?
}

// 主题系统
protocol ThemeProvider {
    var backgroundColor: UIColor { get }
    var textColor: UIColor { get }
    var codeBlockColor: UIColor { get }
}
```

---

*版本：v1.0 | 创建：2026-03-10 | 技术负责人：待分配*
