# 编译原理核心：从源码到机器码

## 编译流水线

```
源码 → 词法分析 → 语法分析 → 语义分析 → 中间代码生成
     → 优化 → 目标代码生成 → 可执行文件
```

## 词法分析 (Lexer)

- 输入：字符流
- 输出：Token 流 `[("keyword", "if"), ("identifier", "x"), ...]`
- 用正则或有限自动机 (DFA)

## 语法分析 (Parser)

- 输入：Token 流
- 输出：AST (抽象语法树)
- 方法：递归下降 (易懂)、LR(1) (强大)
- 常见工具：ANTLR、Bison/Yacc、Tree-sitter

## 语义分析
- 类型检查
- 作用域分析
- 符号表管理

## 中间表示 (IR)

```
LLVM IR 示例：
define i32 @add(i32 %a, i32 %b) {
  %sum = add i32 %a, %b
  ret i32 %sum
}
```

## 优化类型

| 优化 | 例子 |
|------|------|
| 常量折叠 | `2*3` → `6` |
| 死代码消除 | 删除永不执行的代码 |
| 内联 | 把小函数调用替换为函数体 |
| 循环展开 | 减少循环控制开销 |

## 学习资源
- 《Compilers: Principles, Techniques, and Tools》(龙书)
- Crafting Interpreters (适合入门)
- LLVM 官方教程
