# Git 进阶：高效协作

## 合并策略

```bash
# Merge（保留完整历史）
git merge feature/login

# Rebase（线性历史）
git rebase main

# Squash（多个提交合并为一个）
git rebase -i HEAD~3
```

## Submit and Recover

```bash
git stash                  # 暂存未完成的工作
git stash pop              # 恢复最近一次暂存
git stash list             # 查看所有暂存

git revert <commit>        # 安全地撤销（生成新 commit）
git reset --soft HEAD~1    # 撤销提交但保留修改
git checkout -- <file>     # 丢弃文件的修改
```

## Cherry-Pick and Bisect

```bash
git cherry-pick <commit>   # 选择性合并某个提交

git bisect start
git bisect bad HEAD
git bisect good <last-good>
# Git 自动二分查找引入 bug 的提交
```

## Commit 消息规范

```
<type>(<scope>): <subject>

<body>
```

| type | 含义 |
|------|------|
| feat | 新功能 |
| fix | 修复 |
| refactor | 重构 |
| docs | 文档 |
| test | 测试 |
| chore | 构调整 |
