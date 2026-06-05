# Java 核心：面向对象与工程化入口

## Java 适合学什么

Java 的价值不只是语法，而是它把大型工程常见问题都放到了主线里：

- 面向对象建模
- 接口和抽象
- 集合框架
- 异常处理
- 泛型
- 多线程
- JVM 运行时
- Maven / Gradle 工程管理

学 Java 的目标：**写出结构清晰、可维护、可扩展的工程代码**。

## 基础语法

```java
public class Main {
    public static void main(String[] args) {
        int age = 20;
        String name = "Alice";

        if (age >= 18) {
            System.out.println(name + " is adult");
        }
    }
}
```

Java 程序从 `main` 方法进入：

```java
public static void main(String[] args)
```

编译运行：

```bash
javac Main.java
java Main
```

## 类型系统

| 类型 | 说明 |
|---|---|
| `int` / `long` | 整数 |
| `float` / `double` | 浮点 |
| `boolean` | 布尔 |
| `char` | 字符 |
| `String` | 字符串对象 |
| class | 引用类型 |

基本类型保存值，引用类型保存对象引用。

```java
int a = 10;
String s = "hello";
```

## 类和对象

```java
class Student {
    private int id;
    private String name;

    public Student(int id, String name) {
        this.id = id;
        this.name = name;
    }

    public String getName() {
        return name;
    }
}
```

核心规则：

- 字段尽量 `private`
- 通过方法暴露行为
- 构造函数保证对象创建后处于合法状态

## 继承和接口

继承表达“是什么”，接口表达“能做什么”。

```java
interface Payable {
    void pay(int amount);
}

class AliPay implements Payable {
    @Override
    public void pay(int amount) {
        System.out.println("pay " + amount);
    }
}
```

工程中优先依赖接口：

```java
class OrderService {
    private final Payable payable;

    public OrderService(Payable payable) {
        this.payable = payable;
    }
}
```

这样更容易测试和替换实现。

## 集合框架

| 接口 / 类 | 用途 |
|---|---|
| `List` | 有序、可重复 |
| `ArrayList` | 动态数组，随机访问快 |
| `LinkedList` | 链表，工程中少用 |
| `Set` | 去重 |
| `HashSet` | 哈希集合 |
| `Map` | key-value 映射 |
| `HashMap` | 哈希表 |
| `TreeMap` | 红黑树，有序 key |

```java
import java.util.*;

Map<String, Integer> count = new HashMap<>();
count.put("apple", 3);
count.put("banana", 2);

System.out.println(count.getOrDefault("orange", 0));
```

选型：

- 查找快：`HashMap` / `HashSet`
- 保持插入顺序：`LinkedHashMap`
- 按 key 排序：`TreeMap`
- 顺序列表：`ArrayList`

## 泛型

泛型让类型错误提前在编译期暴露。

```java
List<String> names = new ArrayList<>();
names.add("Alice");
String first = names.get(0);
```

常见泛型方法：

```java
public static <T> T first(List<T> list) {
    return list.get(0);
}
```

不要滥用复杂泛型。能让接口更清晰才值得加。

## 异常处理

```java
try {
    int x = Integer.parseInt("123");
} catch (NumberFormatException e) {
    System.out.println("bad number");
} finally {
    System.out.println("done");
}
```

两类异常：

| 类型 | 说明 |
|---|---|
| Checked Exception | 编译器要求处理，如 `IOException` |
| Runtime Exception | 运行期错误，如 `NullPointerException` |

工程经验：

- 不要吞异常
- 异常信息要包含上下文
- 业务异常和系统异常分开
- 能提前校验就不要靠异常控制正常流程

## Stream API

适合表达集合转换、过滤、聚合。

```java
List<String> names = List.of("Alice", "Bob", "Anna");

List<String> result = names.stream()
    .filter(name -> name.startsWith("A"))
    .map(String::toUpperCase)
    .toList();
```

Stream 代码要保持可读。链太长时拆成普通循环更好。

## 多线程基础

```java
Thread t = new Thread(() -> {
    System.out.println("running");
});
t.start();
```

实际工程更常用线程池：

```java
import java.util.concurrent.*;

ExecutorService pool = Executors.newFixedThreadPool(4);
pool.submit(() -> System.out.println("task"));
pool.shutdown();
```

必须理解：

- 线程创建有成本
- 共享变量有竞态条件
- `synchronized` 保护临界区
- 线程池要正确关闭

## JVM 入门

Java 代码运行链路：

```
.java -> javac -> .class bytecode -> JVM -> machine code
```

JVM 重点：

- 类加载
- 堆、栈、方法区
- 垃圾回收
- JIT 编译
- 监控和调优

最常见的问题：

| 问题 | 方向 |
|---|---|
| `OutOfMemoryError` | 堆太小 / 内存泄漏 / 大对象过多 |
| 频繁 GC | 对象创建太多 / 堆配置不合理 |
| 线程卡死 | 死锁 / 阻塞 I/O / 锁竞争 |

## Maven 项目结构

```
project/
  pom.xml
  src/
    main/
      java/
    test/
      java/
```

常用命令：

```bash
mvn test
mvn package
```

`pom.xml` 管理依赖、插件、构建生命周期。学 Java 后端必须熟悉 Maven 或 Gradle。

## 学习路线

1. 基础语法、类、对象
2. 集合、泛型、异常
3. I/O、文件、序列化
4. 多线程和线程池
5. JVM 基础、GC、内存模型
6. Maven、JUnit、日志
7. Spring Boot、数据库、Web API

Java 学到后面，重点从“会写语法”转成“会设计边界”：哪些是实体，哪些是服务，哪些是接口，哪些依赖不能反过来。
