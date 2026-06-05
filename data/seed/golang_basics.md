# Go 语言核心：简单、并发、高性能

## Go 的设计哲学
- 没有类继承，用组合
- 内置并发原语（goroutine + channel）
- 编译成单一二进制文件
- 强类型 + 垃圾回收
- `gofmt` 统一代码风格

## 基础语法

```go
package main

import "fmt"

func main() {
    name := "Alice"  // 短变量声明
    var age int = 25
    fmt.Printf("%s is %d years old\n", name, age)
}
```

## 并发模型

```go
// goroutine - 轻量级线程
go func() {
    fmt.Println("running in background")
}()

// channel - goroutine 间通信
ch := make(chan string, 1)
ch <- "hello"   // 发送
msg := <-ch     // 接收

// select - 多路复用
select {
case msg := <-ch1:
    fmt.Println(msg)
case <-time.After(1 * time.Second):
    fmt.Println("timeout")
}
```

## 错误处理

```go
// Go 没有 try/catch，用多返回值
func divide(a, b float64) (float64, error) {
    if b == 0 {
        return 0, fmt.Errorf("division by zero")
    }
    return a / b, nil
}

result, err := divide(10, 0)
if err != nil {
    fmt.Println("Error:", err)
}
```

## 常用模式
| 模式 | 说明 |
|------|------|
| defer | 函数返回前执行，常用于关闭资源 |
| interface{} | 空接口，类似 any |
| Context | 传递取消信号和超时控制 |
| sync.Mutex | 互斥锁 |
| sync.WaitGroup | 等待一组 goroutine 完成 |

## 适合场景
- 网络服务和 API
- CLI 工具
- 微服务
- DevOps 工具（Docker/K8s 用 Go 写的）
- 不推荐 GUI 和重型 ML 训练
