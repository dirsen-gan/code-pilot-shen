# Dart & Flutter：一套代码，多端运行

## Flutter 架构
- Dart 语言（由 Google 开发）
- Widget 万物皆组件
- Skia/Impeller 渲染引擎
- 支持 iOS/Android/Web/Desktop

## Dart 基础

```dart
// 变量
var name = 'Alice';
final age = 25;     // 运行时常量
const PI = 3.14;    // 编译时常量

// 空安全
String? nullableString = null;
String nonNull = nullableString ?? 'default';

// 函数
int add(int a, int b) => a + b;

// List 和 Map
var list = [1, 2, 3];
var map = {'name': 'Alice', 'age': 25};
```

## Flutter Widget

```dart
class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      home: Scaffold(
        appBar: AppBar(title: Text('Code Pilot')),
        body: Center(
          child: Text('Hello Flutter'),
        ),
      ),
    );
  }
}
```

## 状态管理

| 方案 | 适用场景 |
|------|---------|
| setState | 简单局部状态 |
| Provider | 中小型应用 |
| Riverpod | 现代推荐方案 |
| Bloc | 大型复杂应用 |
| GetX | 轻量全功能 |
