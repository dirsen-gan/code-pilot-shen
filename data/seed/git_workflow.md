# Git 工作流：从单兵到团队

## Git 不是 GitHub

Git = 分布式版本控制工具，本地命令行。GitHub/GitLab/Gitee = 托管平台 + Web UI。**没 GitHub 你也能用 Git**，只是协作不方便。

## 三大工作区

```
Working Directory ── git add ──→ Staging Area (Index) ── git commit ──→ Local Repo
       工作区                          暂存区                              本地仓库
                                                                              ↓
                                                                          git push
                                                                              ↓
                                                                        Remote Repo
                                                                          远程仓库
```

理解这个三段式，90% 的 Git 困惑就消失了。

## 必备 30 个命令

```bash
# 配置
git config --global user.name "Alice"
git config --global user.email "alice@example.com"
git config --global pull.rebase true     # pull 默认用 rebase 不 merge
git config --global init.defaultBranch main

# 仓库初始化
git init                       # 初始化新仓库
git clone <url>               # 克隆远程仓库

# 看状态
git status                    # 看当前状态
git log --oneline -10         # 看最近 10 条
git log --graph --all         # 图形化看所有分支
git diff                      # 看工作区 vs 暂存区
git diff --staged             # 看暂存区 vs 上次提交
git blame <file>              # 看每行谁改的

# 修改与提交
git add <file>                # 加到暂存区
git add -p                    # 交互式加（按 hunk）
git commit -m "fix: ..."      # 提交
git commit --amend            # 修补上一次提交
git reset HEAD <file>         # 把文件从暂存区拉回工作区
git checkout -- <file>        # 丢弃工作区改动（危险）
git restore <file>            # 同上（新版替代）

# 分支
git branch                    # 列本地分支
git branch -a                 # 列所有分支（含远程）
git checkout -b feat/xxx      # 创建并切换
git switch feat/xxx           # 新版切换（替代 checkout）
git merge feat/xxx            # 合并分支
git rebase main               # rebase 到 main
git branch -d feat/xxx        # 删除分支（已合并）
git branch -D feat/xxx        # 强删（未合并）

# 远程
git remote -v                 # 看远程配置
git fetch origin              # 拉远程更新（不合并）
git pull                      # fetch + merge / rebase
git push origin feat/xxx      # 推分支
git push -u origin feat/xxx   # 推 + 关联追踪
git push -f                   # 强推（危险，破坏团队协作）

# 高级
git stash                     # 暂存当前修改
git stash pop                 # 取出 stash
git cherry-pick <commit>      # 摘单个 commit 到当前分支
git revert <commit>           # 反向提交（撤销但保留历史）
git reset --hard HEAD~1       # 回退到上一个 commit（丢弃改动）
git reflog                    # 看所有 HEAD 移动历史（救命用）
```

## 主流工作流

### 1. Git Flow（重型）

```
main      o───────────o────────o   (生产)
              \         /
develop    o───o─────o─────────o   (开发主线)
              \       /
feature        o─────o              (功能分支)
```

分支：main / develop / feature/* / release/* / hotfix/*。流程严格。**适合**：版本化软件（桌面应用、SDK）。**不适合**：互联网快速迭代。

### 2. GitHub Flow（轻型，最常用）

```
main      o───o───o───o───o
              \         /
feat           o───o───
                  ↑ PR
```

只有 main + feature 分支。流程：
1. 从 main 切 feature
2. 写代码 + 提交
3. 推到远程开 PR
4. Code review + CI 通过 → merge 到 main
5. main 自动部署

**适合**：互联网产品、SaaS、CI/CD 成熟的团队。

### 3. Trunk-Based Development（最激进）

所有人直接往 main 提交（小批量），用 feature flag 控制功能开关。Google / Facebook 的内部模式。**适合**：自动化测试覆盖率极高的团队。

## Commit Message 规范（Conventional Commits）

```
<type>(<scope>): <subject>

<body>

<footer>
```

`type` 必须是：
- `feat` 新功能
- `fix` bug 修复
- `docs` 文档
- `style` 格式化（不影响代码）
- `refactor` 重构（既不是新功能也不是修复）
- `perf` 性能优化
- `test` 测试
- `chore` 杂事（依赖更新、配置）

例子：
```
feat(auth): add JWT refresh endpoint

- POST /api/auth/refresh accepts refresh_token
- Returns new access_token + rotated refresh_token
- Old refresh_token invalidated immediately

Closes #123
```

好处：
1. 自动生成 CHANGELOG
2. 一眼看出影响范围
3. 半结构化便于 AI 总结

## merge vs rebase 之争

```
原始：
main      A───B───C
              \
feat           D───E

git merge feat 后：
main      A───B───C───────M (merge commit)
              \         /
feat           D───E───

git rebase main 后：
main      A───B───C
                      \
feat-rebased           D'───E'
```

| 选项 | 优点 | 缺点 |
|---|---|---|
| merge | 保留真实历史 | 历史枝枝叉叉乱 |
| rebase | 历史线性整洁 | 改写历史，**已 push 的不要 rebase** |

**经验法则**：
- **本地未推送的 commit** —— 随便 rebase，整理干净再推
- **已推送的公共分支** —— 永远 merge，不要 rebase
- **PR 合入主干** —— 用 squash merge（把所有 commit 压缩成 1 个）

## 解决冲突

```
<<<<<<< HEAD
你的代码
=======
对方的代码
>>>>>>> branch-name
```

手工编辑冲突区，删掉标记，保留正确版本。然后：

```bash
git add <conflicted-file>
git rebase --continue   # 或 git commit
```

VS Code 内置冲突解决 UI，按按钮选 "Accept Current / Incoming / Both" 比手工编辑省心。

## 救命操作

### 1. 提交错了想撤回

```bash
# 改了文件还没 add
git restore <file>

# add 了还没 commit
git restore --staged <file>

# commit 了还没 push（保留改动）
git reset --soft HEAD~1

# commit 了还没 push（丢弃改动）
git reset --hard HEAD~1
```

### 2. push 错了

```bash
# 错的 commit 撤掉但保留历史
git revert <bad-commit>
git push

# 强推（团队会哭，谨慎）
git reset --hard <good-commit>
git push -f
```

### 3. 分支删错

```bash
git reflog                       # 找回那个分支头
git checkout -b recovered <hash> # 恢复
```

`git reflog` 是核武器。Git 不会真的删历史，所有 HEAD 移动都记录 90 天。

## .gitignore 核心规则

```
# 忽略所有 .log 文件
*.log

# 不忽略某个特定 .log 文件
!important.log

# 只忽略根目录的 build/，子目录不忽略
/build/

# 忽略所有名为 node_modules 的目录（任意层级）
node_modules/

# 忽略 .env 但保留 .env.example
.env
!.env.example
```

## Git 钩子

```bash
.git/hooks/pre-commit           # commit 前跑（检查 lint/test）
.git/hooks/commit-msg           # 检查提交消息格式
.git/hooks/pre-push             # push 前跑
```

实战工具：
- **Husky**（Node）/ **pre-commit**（Python）—— 跨平台 hook 管理
- **lint-staged** —— 只对 staged 文件跑 lint
- **commitlint** —— 强制 Conventional Commits

## 常见误区

1. **commit 太大** —— 一个 commit 改 50 个文件 800 行，没法 review。每个 commit 一个原子改动
2. **commit 消息糊** —— "fix bug" / "update" / "wip" 完全无信息
3. **不写 PR 描述** —— 让 reviewer 猜你改了啥
4. **直接在 main 改** —— 失去同行评审机会
5. **不 pull 就 push** —— 报错才发现别人提交了
6. **滥用强推** —— 队友的 commit 一夜消失
7. **不学 rebase -i** —— 整理历史的神器

## 进阶必学

```bash
git rebase -i HEAD~5         # 交互式 rebase，整理最近 5 个 commit
git bisect start             # 二分查找哪个 commit 引入了 bug
git worktree add ../v2 main  # 同时 checkout 多个分支到不同目录
git submodule add <url>      # 子模块（嵌套仓库）
git lfs                      # 大文件支持
```

`git bisect` 救我们多次。3000 个 commit 找哪一次开始 fail，二分 10 次就定位到了。
