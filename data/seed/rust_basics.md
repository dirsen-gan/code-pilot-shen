# Rust 核心：零成本抽象 + 内存安全

## 为什么学 Rust
- 无 GC 的内存安全（所有权系统）
- C/C++ 级别的性能
- 编译器就是最好的老师
- 连续 8 年 Stack Overflow 最受喜爱语言
- 适合系统编程、WebAssembly、嵌入式

## 所有权 (Ownership) - Rust 的核心

```rust
fn main() {
    let s1 = String::from("hello");
    let s2 = s1;  // s1 所有权转移给 s2，s1 不能再被使用
    // println!("{}", s1);  // 编译错误！
}
```

## 借用 (Borrowing)

```rust
fn print_len(s: &String) {  // 不可变借用
    println!("len = {}", s.len());
}

fn append(s: &mut String) {  // 可变借用
    s.push_str(" world");
}
// 同一时刻只能有一个可变引用或多个不可变引用
```

## 生命周期

```rust
// 'a 标注生命周期，告诉编译器返回值活得和谁一样长
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() { x } else { y }
}
```

## 常用类型

| 类型 | 说明 |
|------|------|
| `Option<T>` | Some(T) 或 None，替代 null |
| `Result<T, E>` | Ok(T) 或 Err(E)，替代异常 |
| `Vec<T>` | 动态数组 |
| `HashMap<K, V>` | 哈希表 |
| `Box<T>` | 堆分配 |
| `Rc<T>` / `Arc<T>` | 引用计数 |

## 错误处理

```rust
fn read_file(path: &str) -> Result<String, io::Error> {
    let content = std::fs::read_to_string(path)?;  // ? 传播错误
    Ok(content)
}
```

## 适合 vs 不适合
- 适合：系统编程、WebAssembly、CLI、网络服务、嵌入式
- 不适合：快速原型、数据科学探索、GUI 应用
