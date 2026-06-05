# Python 核心：快速表达想法，也要写得稳

## Python 适合学什么

Python 的优势是表达效率和生态：

- 脚本自动化
- 数据处理
- Web 后端
- 爬虫
- AI / 机器学习
- 测试和工具开发

学 Python 不只是学“简单语法”，还要学会写可维护的模块、处理异常、管理依赖和测试。

## 基础语法

```python
name = "Alice"
age = 20

if age >= 18:
    print(f"{name} is adult")
else:
    print(f"{name} is young")
```

Python 用缩进表示代码块。缩进不是风格问题，是语法。

## 常用数据类型

| 类型 | 用途 |
|---|---|
| `int` / `float` | 数字 |
| `str` | 字符串 |
| `list` | 有序可变列表 |
| `tuple` | 有序不可变序列 |
| `dict` | key-value 映射 |
| `set` | 去重集合 |
| `bool` | 布尔 |

```python
nums = [1, 2, 3]
user = {"name": "Alice", "age": 20}
tags = {"python", "backend", "ai"}
```

## 函数

```python
def add(a: int, b: int) -> int:
    return a + b
```

默认参数不要用可变对象：

```python
# 错误示例
def append_bad(x, items=[]):
    items.append(x)
    return items

# 正确示例
def append_ok(x, items=None):
    if items is None:
        items = []
    items.append(x)
    return items
```

## 列表推导和生成器

```python
squares = [x * x for x in range(10)]
even = [x for x in range(10) if x % 2 == 0]
```

生成器适合处理大数据流：

```python
def read_lines(path):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            yield line.strip()
```

列表一次性占内存，生成器按需产出。

## 模块和包

一个文件就是一个模块：

```python
# math_utils.py
def add(a, b):
    return a + b
```

导入：

```python
from math_utils import add
```

项目变大后，不要所有代码都放 `main.py`。推荐结构：

```
project/
  pyproject.toml
  src/
    app/
      __init__.py
      main.py
      services.py
  tests/
    test_services.py
```

## 面向对象

Python 的类适合表达有状态对象。

```python
class Counter:
    def __init__(self):
        self.value = 0

    def inc(self):
        self.value += 1

c = Counter()
c.inc()
print(c.value)
```

数据容器优先用 `dataclass`：

```python
from dataclasses import dataclass

@dataclass
class User:
    id: int
    name: str
```

## 异常处理

```python
try:
    n = int("123")
except ValueError as e:
    print(f"bad number: {e}")
```

工程习惯：

- 捕获具体异常，不要裸 `except`
- 异常信息要带上下文
- 文件、网络、数据库操作都要考虑失败
- 不要把错误静默吞掉

## 文件读写

```python
from pathlib import Path

path = Path("data.txt")
text = path.read_text(encoding="utf-8")
path.write_text(text.upper(), encoding="utf-8")
```

优先使用 `pathlib`，比手写字符串路径更稳。

## 类型注解

类型注解不会让 Python 变成静态语言，但能显著提升可读性和工具检查能力。

```python
def total(prices: list[float]) -> float:
    return sum(prices)
```

常用工具：

- `pyright`
- `mypy`
- IDE 类型提示

## 虚拟环境和依赖

现代 Python 项目建议用 `uv`：

```bash
uv init
uv add requests
uv run python -m app.main
```

传统方式：

```bash
python -m venv .venv
pip install requests
```

不要把依赖装进系统 Python。每个项目单独环境。

## 测试

```python
# app/calc.py
def add(a, b):
    return a + b
```

```python
# tests/test_calc.py
from app.calc import add

def test_add():
    assert add(1, 2) == 3
```

运行：

```bash
pytest
```

最少给核心函数和容易出错的边界条件写测试。

## 常见坑

| 坑 | 说明 |
|---|---|
| 可变默认参数 | 多次调用共享同一个对象 |
| 浮点误差 | `0.1 + 0.2 != 0.3` |
| 深浅拷贝 | 嵌套对象复制容易踩坑 |
| 全局变量 | 测试和并发时容易混乱 |
| 动态类型 | 错误可能到运行时才暴露 |

## 学习路线

1. 基础语法、函数、数据类型
2. 文件、异常、模块
3. 面向对象、dataclass、类型注解
4. 标准库：`pathlib`、`json`、`datetime`、`collections`
5. 测试：pytest
6. Web：FastAPI / Django
7. 数据与 AI：numpy / pandas / PyTorch

Python 最适合快速把想法变成能运行的东西，但工程里要主动补类型、测试、目录结构和依赖管理。
