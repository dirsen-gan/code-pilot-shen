# Kotlin 核心：Android + 后端一把梭

## 为什么选 Kotlin
- Google 官方 Android 语言
- 100% Java 互操作
- 空安全（Null Safety）
- 协程（Coroutines）简化异步
- 可以写后端（Ktor/Spring）
- 可以写前端（Kotlin/JS）
- 可以写 iOS（Kotlin Multiplatform）

## 基础语法

```kotlin
// val（不可变） vs var（可变）
val name = "Alice"
var age = 25

// 空安全
var email: String? = null
val length = email?.length ?: 0  // Elvis 操作符

// 数据类 (data class)
data class User(val id: Int, val name: String)

// when 表达式
val result = when (status) {
    200 -> "OK"
    in 400..499 -> "Client Error"
    else -> "Unknown"
}
```

## 协程

```kotlin
// 轻量级并发
suspend fun fetchData(): String {
    return withContext(Dispatchers.IO) {
        // 网络请求
        "data"
    }
}

// 并发执行
coroutineScope {
    val deferred1 = async { fetchFromApi1() }
    val deferred2 = async { fetchFromApi2() }
    val result = deferred1.await() + deferred2.await()
}
```

## 扩展函数和 Scope Functions

| 函数 | 用途 |
|------|------|
| `let` | 非空对象执行 |
| `apply` | 配置对象 |
| `run` | 执行+返回结果 |
| `also` | 额外操作 |
| `with` | 对对象多次操作 |
