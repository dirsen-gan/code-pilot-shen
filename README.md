# Code Pilot Backend — 安装与运行说明

> AI 学习陪练系统：4 智能体协作（画像 / 路径规划 / 节点讲解 / 测评）+ RAG 检索增强 + Grok 联网搜索 fallback + JWT 鉴权 + PWA 前端

本目录提供两种安装方式，**任选其一**即可。推荐 Docker。

---

## 方式一：Docker（推荐，约 5-10 分钟）

### 前置要求
- 安装 [Docker Desktop](https://www.docker.com/products/docker-desktop/)（Windows / macOS / Linux 通用）
- 端口 `8000` 未被占用

### 启动步骤

在当前 `source/` 目录下打开终端，执行：

```bash
docker compose up -d --build
```

首次构建约 5-10 分钟（拉取 Python 镜像 + 装依赖）。完成后访问：

- 应用首页：<http://localhost:8000>
- 接口文档：<http://localhost:8000/docs>

### 常用命令

```bash
docker compose logs -f       # 查看实时日志
docker compose restart       # 重启
docker compose down          # 停止并删除容器（数据保留在 ./.chroma 和 ./db_data）
docker compose down -v       # 停止并清空数据卷
```

---

## 方式二：直接运行源码（约 3-5 分钟）

### 前置要求
- Python **3.11 或更高版本**
- 端口 `8000` 未被占用

### Windows

1. 双击 `install.bat`，等待依赖安装完成
2. 双击 `run.bat`，看到 `Uvicorn running on ...` 即启动成功
3. 浏览器打开 <http://localhost:8000>

### macOS / Linux

```bash
chmod +x install.sh run.sh
./install.sh
./run.sh
```

---

## 验证安装成功

浏览器打开 <http://localhost:8000>，应看到 Code Pilot 的登录页（深色 PWA 界面）。注册新账号后：

1. **Step 1 画像**：输入 "我想学 Python，零基础" → 生成结构化学习者画像
2. **Step 2 学习路径**：基于画像自动生成 DAG 学习路径
3. **Step 3 节点讲解**：点开任一节点，AI 流式生成 Markdown 讲解
   - 可以在自由提问框输入任意问题（本地 RAG 不命中时自动切 Grok 联网搜索）
   - 勾选 "🌐 强制联网搜索" 可强制走 Grok
4. **Step 4 测评**：描述当前理解 → AI 量化打分 + 强弱项分析
5. **工具箱 - AI 画图**：调用 OpenAI 兼容 API 生成图片

---

## 环境变量说明 (`.env`)

本仓库的 `.env` 文件已预填**比赛专用临时凭据**，开箱即用。如需替换：

| 变量 | 说明 |
|---|---|
| `OPENAI_API_KEY` / `OPENAI_BASE_URL` | DashScope 凭据，4 个 Agent 默认走这里（qwen-plus）|
| `OPENAI_MODEL` | DashScope 模型名（默认 `qwen-plus`） |
| `EMBEDDING_MODEL` | RAG 嵌入模型（默认 `text-embedding-v3`，DashScope）|
| `CLAUDE_API_KEY` / `CLAUDE_BASE_URL` / `CLAUDE_MODEL` | PlannerAgent 专用（NewAPI 中转的 GPT 系列）|
| `PLANNER_LLM_PROVIDER=openai_claude` | 让 PlannerAgent 走上面的 GPT 中转 |
| `GROK_API_KEY` / `GROK_BASE_URL` / `GROK_MODEL` | Grok 联网搜索（`grok-4.20-fast`）|
| `RAG_FALLBACK_THRESHOLD` | RAG 命中分数低于此值时切 Grok（默认 `0.5`） |
| `JWT_SECRET` | JWT 签名密钥，生产环境必须改 |

---

## 项目结构

```
source/
├── app/                       # 后端代码
│   ├── main.py                # FastAPI 入口
│   ├── api/routes.py          # 全部 HTTP/SSE 端点
│   ├── agents/                # 4 个智能体 + base_agent
│   ├── core/
│   │   ├── config.py          # 配置加载
│   │   ├── security.py        # JWT + bcrypt 密码哈希
│   │   └── llm_gateway/       # 5 种 LLM 适配器（Strategy + Factory）
│   ├── db/                    # SQLAlchemy 模型 + ChromaDB 向量库
│   └── prompts/               # YAML 系统提示词
├── static/                    # PWA 前端（单页 HTML + manifest + SW）
├── data/seed/                 # 8 份 Markdown 教材
├── scripts/ingest.py          # 教材入库脚本
├── .chroma/                   # 预先入库的向量数据库（开箱即用）
├── .env                       # 环境变量（含比赛专用 key）
├── requirements.txt           # Python 依赖
├── Dockerfile                 # Docker 镜像构建
├── docker-compose.yml         # Docker 编排
├── install.bat / install.sh   # Windows / Unix 安装脚本
└── run.bat / run.sh           # Windows / Unix 启动脚本
```

---

## 故障排查

| 现象 | 原因 / 解决 |
|---|---|
| `pip install` 卡在某个包 | 切清华源（脚本已默认使用），或挂代理 |
| 启动时 `port 8000 already in use` | 改 `docker-compose.yml` / `run.bat` 里的端口为 `8001` 等 |
| 注册/登录返回 500 | 检查 `JWT_SECRET` 是否被修改成空值 |
| Step 3 节点讲解 502 | DashScope key 用完额度，去 https://dashscope.console.aliyun.com 充值或换 key |
| Grok 切换提示出现但回答空白 | NewAPI 中转 grok 渠道暂时不可用，重试或调整 `GROK_MODEL` |

---

## 技术栈

- **后端**：FastAPI 0.110+ / Uvicorn / SQLAlchemy 2.0 (async) / Pydantic 2 / SSE-Starlette
- **前端**：原生 HTML + TailwindCSS (CDN) + marked + highlight.js + PWA
- **数据**：SQLite (用户/画像/路径/消息) + ChromaDB (向量库)
- **LLM**：DashScope qwen-plus / xAI Grok / OpenAI Codex（通过 NewAPI 中转）/ DashScope text-embedding-v3
- **鉴权**：JWT (HS256) + bcrypt
- **部署**：Docker + uvicorn ASGI

---

## 联系方式
作品中的具体技术细节请参考"03设计与开发文档"目录。
