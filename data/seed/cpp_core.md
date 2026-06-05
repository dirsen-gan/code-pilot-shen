# C++ 核心：性能、抽象和资源管理

## C++ 适合学什么

C++ 同时接近底层又支持高级抽象，适合：

- 高性能服务
- 游戏引擎
- 图形渲染
- 数据库和存储系统
- 编译器
- 交易系统
- 算法竞赛

学 C++ 的目标：**理解资源生命周期，并用抽象控制复杂度**。

## 从 C 到 C++ 的关键变化

| C | C++ |
|---|---|
| 函数 + 结构体 | 类、对象、封装 |
| 手动 `malloc/free` | 构造/析构、RAII、智能指针 |
| 宏和函数指针 | 模板、lambda、泛型编程 |
| 标准库较小 | STL 容器和算法 |
| 错误码常见 | 异常 / `std::optional` / `std::expected` |

C++ 不是“带类的 C”。现代 C++ 应该优先使用标准库和 RAII，少直接管理裸资源。

## 编译运行

```bash
g++ -std=c++20 main.cpp -o app
./app
```

常用调试编译参数：

```bash
g++ -std=c++20 -Wall -Wextra -g -fsanitize=address main.cpp -o app
```

## 基础结构

```cpp
#include <iostream>
#include <string>

int main() {
    std::string name = "Alice";
    int age = 20;

    if (age >= 18) {
        std::cout << name << " is adult\n";
    }
    return 0;
}
```

标准库内容通常在 `std` 命名空间下。

## 引用和值传递

```cpp
void add_one(int x) {
    x += 1;
}

void add_one_ref(int& x) {
    x += 1;
}
```

传大对象时优先传 `const&`，避免复制：

```cpp
void print_name(const std::string& name) {
    std::cout << name << "\n";
}
```

## 类和构造函数

```cpp
#include <string>

class User {
public:
    User(int id, std::string name)
        : id_(id), name_(std::move(name)) {}

    const std::string& name() const {
        return name_;
    }

private:
    int id_;
    std::string name_;
};
```

习惯：

- 成员变量保持私有
- 构造函数初始化对象合法状态
- 只暴露必要接口
- 不随便写 getter/setter

## RAII

RAII：资源获取即初始化。对象构造时拿资源，析构时释放资源。

```cpp
#include <fstream>

void write_file() {
    std::ofstream out("data.txt");
    out << "hello\n";
} // out 离开作用域自动关闭文件
```

RAII 是 C++ 最核心的工程思想。文件、锁、内存、网络连接都应该交给对象生命周期管理。

## 智能指针

| 指针 | 用途 |
|---|---|
| `std::unique_ptr` | 独占所有权 |
| `std::shared_ptr` | 共享所有权 |
| `std::weak_ptr` | 打破 shared_ptr 循环引用 |

```cpp
#include <memory>

auto p = std::make_unique<int>(42);
```

优先级：

1. 能不用指针就不用
2. 需要独占所有权，用 `unique_ptr`
3. 真的需要共享所有权，再用 `shared_ptr`
4. 少用裸 `new/delete`

## STL 容器

| 容器 | 底层 | 适合场景 |
|---|---|---|
| `vector` | 动态数组 | 默认首选 |
| `deque` | 分段连续存储 | 头尾增删 |
| `list` | 双向链表 | 很少用 |
| `stack` | 容器适配器 | LIFO |
| `queue` | 容器适配器 | FIFO |
| `priority_queue` | 堆 | TopK / 优先级 |
| `unordered_map` | 哈希表 | 快速 key-value |
| `map` | 红黑树 | 有序 key |
| `set` | 红黑树 | 有序去重 |

大多数情况下先选 `std::vector`。它缓存友好，性能通常比链表更好。

```cpp
#include <vector>
#include <algorithm>

std::vector<int> nums = {3, 1, 2};
std::sort(nums.begin(), nums.end());
```

## 迭代器和算法

STL 算法通过迭代器操作容器。

```cpp
#include <algorithm>
#include <vector>

std::vector<int> nums = {1, 2, 3, 4};
auto it = std::find(nums.begin(), nums.end(), 3);
```

常用算法：

- `sort`
- `find`
- `count`
- `lower_bound`
- `accumulate`
- `unique`
- `reverse`

## Lambda

```cpp
#include <algorithm>
#include <vector>

std::vector<int> nums = {3, 1, 2};
std::sort(nums.begin(), nums.end(), [](int a, int b) {
    return a > b;
});
```

Lambda 常用于排序、自定义回调、局部小函数。

## 模板

模板是 C++ 泛型编程基础。

```cpp
template <typename T>
T max_value(T a, T b) {
    return a > b ? a : b;
}
```

模板很强，但错误信息复杂。新手先会用 STL 和简单模板即可。

## 移动语义

复制可能昂贵，移动可以转移资源所有权。

```cpp
#include <string>
#include <utility>

std::string a = "hello";
std::string b = std::move(a);
```

`std::move` 本身不移动，它只是把对象转换成右值，让移动构造/移动赋值有机会发生。

## 常见坑

| 坑 | 说明 |
|---|---|
| 悬空引用 | 引用了已销毁对象 |
| 迭代器失效 | `vector` 扩容后旧迭代器失效 |
| 双重释放 | 手动管理内存容易出错 |
| 对象切片 | 基类值接收派生类对象导致信息丢失 |
| 未定义行为 | 越界、野指针、未初始化读取 |

避免方式：

- 使用标准容器
- 使用智能指针
- 打开编译警告
- 用 sanitizer
- 给复杂资源写 RAII 包装

## 学习路线

1. 基础语法、引用、类、构造/析构
2. STL：`vector`、`string`、`unordered_map`、算法
3. RAII、智能指针、异常安全
4. 模板、lambda、移动语义
5. 并发：`thread`、`mutex`、`future`
6. CMake、单元测试、性能分析
7. 做项目：线程池、内存池、HTTP server、KV 存储

C++ 的难点不是语法多，而是每段代码都隐含所有权、生命周期和性能代价。能把这三件事说清楚，才算真正入门。
