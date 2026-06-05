# PHP 核心：Web 开发的经典工具

## PHP 现状
- PHP 8.x 性能大幅提升（JIT）
- Laravel/Symfony 生态成熟
- 全球 ~77% 网站后端是 PHP
- 适合快速 Web 开发

## 基础语法

```php
<?php
// PHP 8 特性
$name = "Alice";
$age = 25;

// 命名参数
function greet(string $name, int $age = 0): string {
    return "Hello $name, you are $age";
}
echo greet(name: "Bob");

// 箭头函数
$double = fn($x) => $x * 2;
```

## 数组操作

```php
// PHP 的数组就是万能容器
$arr = [1, 2, 3];
$map = ["name" => "Alice", "age" => 25];

// 常用数组函数
array_map(fn($x) => $x * 2, $arr);
array_filter($arr, fn($x) => $x > 1);
array_reduce($arr, fn($carry, $item) => $carry + $item, 0);
```

## 常见安全问题

| 问题 | 错误做法 | 正确做法 |
|------|---------|---------|
| SQL 注入 | `"SELECT * FROM users WHERE id=$id"` | PDO 预处理语句 |
| XSS | `echo $_GET['name']` | `htmlspecialchars()` |
| CSRF | 无 Token | Laravel `@csrf` |
| 文件上传 | 不校验类型 | 白名单校验 MIME + 扩展名 |
