# 整洁代码之道

## 命名原则
- **意图明确**：`elapsedTimeInDays` > `d`
- **避免误导**：`userList` 改成 `users`（不一定是 List 类型）
- **可搜索**：单字母只能用于局部短循环
- **类名名词、方法名动词**

## 函数原则
- **单一职责**：一个函数只做一件事
- **参数不超过 3 个**，多了用对象封装
- **无副作用**：函数不应该偷偷修改全局状态
- **DRY (Don't Repeat Yourself)**

## 注释原则
- 好代码自解释，注释解释 WHY 而非 WHAT
- 不要注释掉的代码——用 Git 历史
- TODO/FIXME 需及时处理

## 错误处理
```python
# 坏
if success: return data
else: return {"error": "failed"}

# 好
try:
    return process()
except ValueError as e:
    raise HTTPException(400, detail=str(e))
```

## 代码审查 Checklist
- 逻辑是否正确
- 是否有安全漏洞
- 是否可读、可维护
- 是否有测试
- 是否有性能问题
