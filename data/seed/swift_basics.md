# Swift 核心：Apple 平台的现代语言

## Swift 特性
- 类型安全 + 类型推断
- 值类型优先（struct/enum）
- Protocol-Oriented Programming
- SwiftUI 声明式 UI

## 基础语法

```swift
// 变量
var name = "Alice"
let age = 25  // 常量

// 可选类型 (Optional)
var email: String? = nil
if let email = email {
    print(email)
} else {
    print("No email")
}

// guard 语句
guard let email = user.email else {
    print("Missing email")
    return
}
```

## Protocol 和 Extension

```swift
protocol Identifiable {
    var id: String { get }
}

extension Identifiable {
    func identify() -> String {
        return "ID: \(id)"
    }
}
```

## SwiftUI

```swift
struct ContentView: View {
    @State private var name = ""

    var body: some View {
        VStack {
            Text("Hello \(name)")
            TextField("Name", text: $name)
        }
    }
}
```

## 内存管理
- Automatic Reference Counting (ARC)
- `weak` / `unowned` 解决循环引用
- 闭包捕获列表 `[weak self]`
