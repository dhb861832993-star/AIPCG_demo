# MDReader - 产品需求文档 (PRD)

## 📌 产品定位

**MDReader = Markdown 版的 Windows 记事本**

- 核心体验：秒开、秒编辑、秒保存
- 目标用户：开发者、写作者、笔记爱好者
- 平台优先级：iOS → Mac → Windows

---

## 🎯 核心指标

| 指标 | 目标值 | 测量方式 |
|------|--------|----------|
| 冷启动时间 | < 500ms | 点击图标到可编辑状态 |
| 文件打开时间 | < 200ms | 选择文件到内容可见 |
| 保存延迟 | < 50ms | 点击保存到写入完成 |
| 安装包大小 | < 15MB | App Store 显示大小 |
| 内存占用 | < 30MB | 打开 1MB 文件时 |

---

## ✨ MVP 功能清单 (iOS v1.0)

### 必须功能 (P0)

```
✅ 文件浏览
   - 系统文件选择器 (UIDocumentBrowser)
   - 最近打开列表 (最多 20 个)
   - 支持 .md / .markdown / .txt

✅ 编辑功能
   - 纯文本编辑 (UITextView)
   - 实时 Markdown 预览 (可选开关)
   - 自动保存 (每次按键后 1 秒静默保存)
   - 撤销/重做 (系统原生手势)

✅ 渲染功能
   - 语法高亮 (代码块/标题/列表/链接)
   - 暗黑模式跟随系统
   - 字体大小调节 (系统滑块)
   - 行号显示 (可选)

✅ 基础操作
   - 新建文件
   - 重命名
   - 删除
   - 分享/导出
```

### 可选功能 (P1 - 后续版本)

```
⬜ 多标签页
⬜ 文件搜索/替换
⬜ 字数统计
⬜ 大纲导航
⬜ iCloud 同步
⬜ 自定义主题
```

---

## 🏗️ 技术架构

### iOS 技术栈

```swift
// 核心框架
- SwiftUI (UI 层)
- UIKit (UITextView 用于编辑)
- TextKit 2 (文本渲染)

// Markdown 解析
- libcmark-sys (C 库 Swift 绑定)
  理由：解析速度最快，内存占用最低

// 文件管理
- UIDocumentBrowserViewController
- FileManager (本地文件)

// 数据缓存
- NSCache (内存缓存已解析 AST)
- UserDefaults (用户设置)
```

### 核心代码结构

```
MDReader/
├── App/
│   ├── MDReaderApp.swift          // 入口
│   └── AppDelegate.swift          // 生命周期
├── Views/
│   ├── FileBrowserView.swift      // 文件浏览
│   ├── EditorView.swift           // 编辑主界面
│   ├── PreviewView.swift          // 预览界面
│   └── SettingsView.swift         // 设置
├── Core/
│   ├── MarkdownParser.swift       // MD 解析器
│   ├── DocumentManager.swift      // 文件管理
│   ├── AutoSaver.swift            // 自动保存
│   └── SyntaxHighlighter.swift    // 语法高亮
└── Models/
    ├── Document.swift             // 文档模型
    └── UserPreferences.swift      // 用户设置
```

---

## ⚡ 性能优化方案

### 1. 启动优化

```swift
// ❌ 不要做
- 不初始化数据库
- 不联网检查更新
- 不加载分析 SDK
- 不预加载主题

// ✅ 要做
- 使用 @main 直接启动
- 首屏直接展示文件列表
- 延迟加载设置项
```

### 2. 文件打开优化

```swift
// 懒加载策略
class DocumentManager {
    // 只读取前 10KB 用于快速展示
    func quickPreview(url: URL) -> String {
        let handle = try! FileHandle(forReadingFrom: url)
        let data = handle.readData(ofLength: 10240)
        return String(data: data, encoding: .utf8) ?? ""
    }
    
    // 后台完整加载
    func fullLoad(url: URL, completion: @escaping (String) -> Void) {
        DispatchQueue.global(qos: .userInitiated).async {
            let content = try! String(contentsOf: url)
            DispatchQueue.main.async {
                completion(content)
            }
        }
    }
}
```

### 3. 编辑优化

```swift
// 使用 UITextView 而非 TextField
// 支持大文件不卡顿

class EditorView: UIView {
    let textView = UITextView()
    
    // 禁用不必要的功能
    textView.isEditable = true
    textView.isSelectable = true
    textView.dataDetectorTypes = []  // 不检测链接
    textView.autocorrectionType = .no  // 关闭自动纠正
}
```

### 4. 保存优化

```swift
// 防抖保存 (1 秒内多次编辑只保存一次)
class AutoSaver {
    private var debounceTimer: Timer?
    
    func scheduleSave(content: String, url: URL) {
        debounceTimer?.invalidate()
        debounceTimer = Timer.scheduledTimer(
            withTimeInterval: 1.0,
            repeats: false
        ) { _ in
            try! content.write(to: url, atomically: true, encoding: .utf8)
        }
    }
}
```

---

## 🎨 UI/UX 规范

### 主界面布局

```
┌─────────────────────────────┐
│  ← 文件.md        ⚙️ 👁️    │  导航栏
├─────────────────────────────┤
│                             │
│  # 标题                      │
│  正文内容...                 │
│  - 列表项                    │
│  ```code```                 │
│                             │
│                             │
└─────────────────────────────┘
     [Aa] 字体大小滑块
```

### 交互细节

- **双击标题栏**：进入全屏模式
- **三指滑动**：撤销/重做
- **长按空白处**：快速新建文件
- **预览模式**：右滑进入，左滑返回编辑

---

## 📦 发布计划

### Phase 1 - iOS MVP (4 周)
```
Week 1: 项目搭建 + 文件浏览
Week 2: 编辑功能 + 自动保存
Week 3: Markdown 渲染 + 语法高亮
Week 4: 性能优化 + TestFlight 测试
```

### Phase 2 - Mac 版本 (2 周)
```
- 使用 Mac Catalyst 移植 iOS 代码
- 适配键盘快捷键
- 优化窗口管理
```

### Phase 3 - Windows 版本 (4 周)
```
方案 A: WinUI 3 + C++ (原生性能)
方案 B: Tauri + Rust (代码复用)

待定，根据 iOS 用户反馈决定
```

---

## 🧪 测试清单

```
✅ 打开 10MB 大文件不卡顿
✅ 连续快速输入不丢字
✅ 断网环境下正常工作
✅ 暗黑模式切换无闪烁
✅ 后台保存不丢失数据
✅ 文件被外部修改后正确刷新
```

---

## 📊 成功指标

| 指标 | 目标 |
|------|------|
| App Store 评分 | ≥ 4.8 星 |
| 次日留存 | ≥ 60% |
| 7 日留存 | ≥ 40% |
| 平均使用时长 | ≥ 15 分钟/天 |

---

*版本：v1.0 | 创建：2026-03-10 | 状态：待评审*
