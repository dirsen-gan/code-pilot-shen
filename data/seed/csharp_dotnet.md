# C# 与 .NET 核心：从桌面到云原生

## C# 演进
- .NET Framework → .NET Core → .NET 5/6/7/8+（统一平台）
- C# 12 最新特性：主构造函数、集合表达式
- 跨平台（Windows/Linux/macOS）

## 基础语法

```csharp
// 顶级语句（C# 9+）
Console.WriteLine("Hello World");

// 类定义
public class User {
    public int Id { get; set; }
    public string Name { get; set; }
    public string? Email { get; set; }  // 可空引用类型
}

// LINQ - C# 的杀手特性
var adults = users.Where(u => u.Age >= 18)
                  .OrderBy(u => u.Name)
                  .Select(u => u.Name);
```

## 异步编程

```csharp
// async/await（C# 5.0 引入）
public async Task<string> GetDataAsync() {
    using var client = new HttpClient();
    var response = await client.GetStringAsync("https://api.example.com");
    return response;
}

// 并行任务
var tasks = new[] { Task1(), Task2(), Task3() };
var results = await Task.WhenAll(tasks);
```

## 常用 NuGet 包

| 包 | 用途 |
|---|---|
| Entity Framework Core | ORM |
| ASP.NET Core | Web 框架 |
| Serilog / NLog | 日志 |
| xUnit / NUnit | 测试 |
| AutoMapper | 对象映射 |
| MediatR | CQRS / Mediator |
| SignalR | 实时通信 |
| Dapper | 轻量 ORM |

## ASP.NET Core Minimal API

```csharp
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/users/{id}", async (int id, AppDbContext db) =>
    await db.Users.FindAsync(id) is User user
        ? Results.Ok(user)
        : Results.NotFound());

app.Run();
```

## 适合场景
- Web API / 微服务
- Windows 桌面应用（WPF/WinUI）
- 游戏开发（Unity）
- 企业级后端
- 移动端（.NET MAUI）
