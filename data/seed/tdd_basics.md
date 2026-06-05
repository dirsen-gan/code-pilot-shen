# 测试驱动开发 TDD

## Red-Green-Refactor 循环

```
Write a failing test (RED)
    ↓
Write minimal code to pass (GREEN)
    ↓
Refactor while keeping tests green
    ↓
Repeat
```

## Python 测试示例

```python
import pytest

# 测试文件: test_calculator.py
def test_add():
    assert add(2, 3) == 5

def test_add_negative():
    assert add(-1, 1) == 0

@pytest.mark.parametrize("a,b,expected", [
    (1, 1, 2),
    (0, 0, 0),
    (-1, 1, 0),
])
def test_add_parametrized(a, b, expected):
    assert add(a, b) == expected
```

## 测试金字塔

```
        / E2E (少，慢，贵)\
       / Integration (中)   \
      / Unit (多，快，便宜)   \
```

## 测试原则 (FIRST)
- **Fast**：测试必须快
- **Independent**：测试间不依赖
- **Repeatable**：每次结果相同
- **Self-Validating**：自动判断通过/失败
- **Timely**：在代码之前写测试
