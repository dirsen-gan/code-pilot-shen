# 面向 AI 的 Python 强化要点

## 为什么 AI 圈选 Python

- 生态：numpy / pandas / scikit-learn / pytorch / huggingface 全在 Python
- 胶水语言：底层用 C/CUDA 加速，上层用 Python 写算法逻辑
- 社区：论文配套代码 90% 是 Python

## 必须吃透的语言特性

### 1. 列表推导与生成器

```python
# 列表推导：一次性产出
squares = [x*x for x in range(1000)]

# 生成器：惰性求值，处理大数据集时内存友好
def stream_lines(path):
    with open(path) as f:
        for line in f:
            yield line.strip()
```

### 2. 装饰器

机器学习代码常用装饰器做：缓存、计时、权限校验。

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def expensive_compute(x):
    ...
```

### 3. 类型注解 + dataclass

让代码可读且能被 IDE 静态检查。

```python
from dataclasses import dataclass

@dataclass
class TrainConfig:
    lr: float = 3e-4
    batch_size: int = 32
    epochs: int = 10
```

### 4. async/await

LLM 应用需要并发调多个 API、流式接收 token。

```python
import asyncio
import httpx

async def fetch(url):
    async with httpx.AsyncClient() as c:
        r = await c.get(url)
        return r.text
```

## 工程化工具链

- **uv**：取代 pip + venv，10 倍速安装
- **ruff**：代替 flake8 + isort，毫秒级检查
- **pyright / mypy**：类型检查
- **pytest**：测试框架
- **rich**：彩色 terminal 输出，调试体验飙升

## 从脚本到工程的过渡

新手常见状态：所有代码堆在一个 `main.py` 或 jupyter notebook。
进阶后：

- 模块化：`models/` `data/` `train/` `infer/`
- 配置外置：用 `pydantic-settings` 或 `hydra` 管理超参
- 日志与监控：`logging` + `wandb` + `tensorboard`
- 版本管理：代码 git，模型 DVC，数据集对象存储
