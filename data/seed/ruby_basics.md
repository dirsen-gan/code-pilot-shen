# Ruby 核心：程序员的快乐语言

## Ruby 哲学
- Everything is an object
- 最小惊讶原则 (Principle of Least Surprise)
- 强调开发者的幸福感
- Rails 框架改变了 Web 开发

## 基础语法

```ruby
# 无需声明类型
name = "Alice"
age = 25

# 字符串插值
puts "#{name} is #{age} years old"

# 符号（Symbol）- 不可变字符串，常用于 Hash key
status = :pending

# 代码块 Block
3.times { |i| puts i }
[1, 2, 3].each { |n| puts n * 2 }
[1, 2, 3].map { |n| n * 2 }  # [2, 4, 6]
```

## Ruby 特有的惯用写法

```ruby
# 条件后置
puts "hello" if condition

# unless（if 的反面）
puts "error" unless valid?

# ||= 懒初始化
@cache ||= expensive_computation

# Splat 操作
first, *rest = [1, 2, 3, 4]
```

## Ruby on Rails 核心概念

| 概念 | 说明 |
|------|------|
| MVC | Model-View-Controller |
| Convention over Configuration | 约定优于配置 |
| ActiveRecord | ORM |
| ERB | 模板引擎 |
| Migrations | 数据库版本控制 |
| Gems | 包管理（Gemfile） |

## 适合场景
- 快速原型和 MVP
- Web 应用（Rails）
- DevOps 脚本（Chef/Puppet）
- 不适合：高性能计算、移动端
