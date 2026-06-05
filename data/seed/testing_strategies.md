# 测试策略：单元 / 集成 / E2E 三件套

## 没测试 = 不敢改

代码没测试，三个月后改一行你都心虚。**测试不是为了发现 bug，是为了让你敢改代码。**

新来的人能不能 30 分钟内提交一个修复？答案取决于你测试覆盖。

## 测试金字塔

```
        ╱──╲
       ╱ E2E╲          少量（5-10%）
      ╱──────╲
     ╱  集成   ╲       中量（20-30%）
    ╱──────────╲
   ╱   单元      ╲     大量（60-70%）
  ╱──────────────╲
```

| 层级 | 范围 | 速度 | 数量 |
|---|---|---|---|
| 单元 | 单个函数 / 类 | 毫秒 | 多 |
| 集成 | 多个组件协作 | 秒级 | 中 |
| E2E | 整个系统 | 十秒-分钟 | 少 |

**反模式：测试冰淇淋（倒金字塔）** —— 一堆 E2E 测试，少量单元。慢、脆、跑半小时还经常 flaky。

## 单元测试：80% 来自这层

只测**一个函数 / 一个类**，所有外部依赖 mock 掉。

### Python pytest

```python
# pytest 是事实标准
import pytest
from app.utils import normalize_email

def test_normalize_email_lowercase():
    assert normalize_email("Alice@EXAMPLE.com") == "alice@example.com"

def test_normalize_email_strips_whitespace():
    assert normalize_email("  alice@example.com  ") == "alice@example.com"

def test_normalize_email_invalid():
    with pytest.raises(ValueError):
        normalize_email("not-an-email")

# Fixture：复用的设置
@pytest.fixture
def sample_users():
    return [User(name="Alice"), User(name="Bob")]

def test_filter_active(sample_users):
    sample_users[0].active = True
    sample_users[1].active = False
    active = filter_active(sample_users)
    assert len(active) == 1

# 参数化：一次写 N 个用例
@pytest.mark.parametrize("input,expected", [
    ("hello", "HELLO"),
    ("world", "WORLD"),
    ("", ""),
])
def test_uppercase(input, expected):
    assert uppercase(input) == expected
```

### Mock 外部依赖

```python
from unittest.mock import patch, MagicMock

@patch("app.services.requests.get")
def test_fetch_user(mock_get):
    mock_get.return_value.json.return_value = {"id": 1, "name": "Alice"}
    user = fetch_user(1)
    assert user.name == "Alice"
    mock_get.assert_called_once_with("https://api.example.com/users/1")
```

**坑**：mock 太多 = 测试和实现强绑定，重构地狱。**只 mock 真正的外部边界（HTTP / DB / 文件 / 时间）**。

## 集成测试：组件协作

测多个模块组合起来工作。最典型：API 端点测试（路由 + 服务 + DB）。

```python
# FastAPI 集成测试
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_create_user_endpoint(client, db_session):
    resp = client.post("/api/users", json={"name": "Alice", "email": "a@x.com"})
    assert resp.status_code == 201
    assert resp.json()["id"] > 0
    # 验证真的入库了
    user = db_session.query(User).filter_by(email="a@x.com").first()
    assert user is not None

def test_create_user_duplicate_email(client):
    client.post("/api/users", json={"name": "Alice", "email": "dup@x.com"})
    resp = client.post("/api/users", json={"name": "Bob", "email": "dup@x.com"})
    assert resp.status_code == 409
```

**关键：用真实数据库（容器化的 Postgres / SQLite in-memory），不要 mock**。集成测的价值就在跑真路径。

```python
# 用 testcontainers 起一次性 Postgres
from testcontainers.postgres import PostgresContainer

@pytest.fixture(scope="session")
def postgres_url():
    with PostgresContainer("postgres:16") as pg:
        yield pg.get_connection_url()
```

## E2E 测试：从用户视角

完整流程：浏览器点击 → 后端处理 → 数据库 → 返回 → 渲染。

| 工具 | 类型 |
|---|---|
| **Playwright** | 现代标杆，多浏览器 + auto-wait + trace |
| Cypress | 开发者体验好，DX 第一 |
| Selenium | 老牌，企业兼容性最好 |

```javascript
// Playwright 例子
import { test, expect } from "@playwright/test";

test("user can register and login", async ({ page }) => {
    await page.goto("https://app.example.com/register");
    await page.fill('[name="username"]', "alice");
    await page.fill('[name="password"]', "P@ss123");
    await page.click('button[type="submit"]');

    await expect(page).toHaveURL(/\/dashboard/);
    await expect(page.locator(".welcome")).toContainText("Hello, alice");
});
```

**E2E 反模式**：把所有功能都用 E2E 覆盖。慢、脆、维护爆炸。**只测最关键的 happy path**：注册→登录→核心操作→登出。其余用单元/集成。

## 测试覆盖率

```bash
pytest --cov=app --cov-report=html
```

| 覆盖率指标 | 含义 |
|---|---|
| 行覆盖（line）| 多少行被执行过 |
| 分支覆盖（branch）| if/else 两条路都走过 |
| 函数覆盖 | 多少函数被调过 |

**80% 行覆盖是合理目标**。100% 是浪费 —— getter/setter / 简单数据类 / 配置加载没必要测。

**注意**：覆盖率高 ≠ 测试好。下面这种 100% 覆盖但毫无价值：

```python
def test_add():
    add(1, 2)  # 覆盖了，但没断言
```

## TDD（测试驱动开发）

```
红 → 绿 → 重构
```

1. **红**：先写一个失败的测试
2. **绿**：写最少代码让测试过
3. **重构**：在测试保护下整理代码

TDD 不是教条，是**思维工具**。难写测试通常意味设计耦合太重，TDD 反向逼你写松耦合的代码。

## 边界测试要点

写完测试问自己：

- [ ] 空输入怎么处理？（空字符串 / 空数组 / null）
- [ ] 超大输入呢？（1MB 字符串 / 100 万元素数组）
- [ ] 边界值？（0、-1、INT_MAX、UTF-8 多字节）
- [ ] 并发场景？（两个 goroutine 同时访问）
- [ ] 异常路径？（网络断、DB 挂、磁盘满）

happy path 测试只是 50%。

## CI/CD 中的测试

```yaml
# GitHub Actions 例子
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env: { POSTGRES_PASSWORD: test }
        ports: ["5432:5432"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -r requirements.txt
      - run: pytest --cov=app --cov-report=xml
      - uses: codecov/codecov-action@v4
```

**最小要求**：
1. PR 必须跑过测试才能 merge
2. main 分支永远绿色
3. 测试失败 → 立即修，不要积累

## 神器：Snapshot Testing

```python
# pytest-snapshot
def test_render_email(snapshot):
    html = render_welcome_email(user)
    snapshot.assert_match(html, "welcome.html")
```

第一次跑生成 baseline 文件，以后跑对比。改了输出会失败，diff 给人看，确认是预期改动后用 `--snapshot-update` 更新。

适合：模板渲染、API 响应结构、组件 HTML。

## 反模式：Flaky Tests（偶尔失败）

最让人崩溃的不是稳定失败，是**90% 通过 10% 失败**。

来源：
- 时间相关（time.sleep / 假设时区）→ 用固定时间 + freezegun
- 顺序相关（依赖前一个测试的副作用）→ 每个测试自己 setup/teardown
- 并发竞态（race condition）→ 加锁 / 等待固定状态
- 外部依赖（网络 / 第三方 API）→ mock / 录制回放（VCR）

flaky 测试出现一次就立即修。否则团队会习惯"重跑一次"，CI 失去信号。

## 文档即测试：Doctest

```python
def divide(a: int, b: int) -> float:
    """
    >>> divide(10, 2)
    5.0
    >>> divide(7, 2)
    3.5
    >>> divide(1, 0)
    Traceback (most recent call last):
    ZeroDivisionError: division by zero
    """
    return a / b
```

跑 `pytest --doctest-modules`，文档示例直接当测试用。

## 测试金字塔的 2026 修订

随着 LLM 写代码能力提升，**单元测试很容易让 LLM 写**。所以：

1. 多写**集成测试**（LLM 不擅长设计）
2. 把核心流程画成**契约测试**（API 输入输出 schema）
3. 用 **property-based testing**（Hypothesis 库）让框架自己造测试用例

新趋势：**用 LLM 自动生成测试用例**（GitHub Copilot Tests / Cursor），人审核。但人仍然是质量底线。
