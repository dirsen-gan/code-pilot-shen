# Scala 核心：融合 OOP 与 FP 的 JVM 语言

## Scala 的设计
- 运行在 JVM 上，与 Java 无缝互操作
- 同时支持 OOP 和函数式编程
- 强大的类型推断
- Apache Spark 的原生语言
- Akka/Pekko 用于分布式系统

## 基础语法

```scala
// val (不可变) vs var (可变)
val name = "Alice"
var age = 25

// 函数定义
def greet(name: String): String = s"Hello $name"

// 匿名函数
val double = (x: Int) => x * 2

// 模式匹配
def describe(x: Any): String = x match {
  case 0 => "zero"
  case s: String => s"string: $s"
  case list: List[_] => s"list of ${list.size}"
  case _ => "unknown"
}
```

## 集合操作

```scala
val nums = List(1, 2, 3, 4, 5)
nums.map(_ * 2)         // List(2, 4, 6, 8, 10)
nums.filter(_ > 2)      // List(3, 4, 5)
nums.foldLeft(0)(_ + _) // 15

// for comprehension
val result = for {
  x <- List(1, 2)
  y <- List("a", "b")
} yield s"$x$y"
```

## 函数式特性

| 特性 | 说明 |
|------|------|
| 不可变集合 | List, Vector, Map 默认不可变 |
| Option[T] | Some/None 替代 null |
| Either[L, R] | 携带错误信息 |
| Try[T] | 处理异常的函数式方式 |
| Future[T] | 异步计算 |
| case class | 不可变数据类 |
| implicit | 隐式转换和参数 |
