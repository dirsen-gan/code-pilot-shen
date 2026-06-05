# 经典算法核心：从面试到工程

## 为什么还要学算法

不是为了刷 LeetCode。**算法是抽象问题的语言**。当你能说出"这是 BFS 的变种" / "这是滑动窗口" / "这是单调栈"，你就比 80% 工程师快。LLM 时代算法仍然不可替代——LLM 帮你写实现，但你得先识别出问题属于哪类。

## 排序：不只是 sort()

| 算法 | 时间 | 空间 | 稳定 | 用途 |
|---|---|---|---|---|
| 快排 | O(n log n) | O(log n) | ❌ | 通用，Python sorted 底层（Timsort + 快排）|
| 归并 | O(n log n) | O(n) | ✅ | 链表 / 大数据外排 |
| 堆排 | O(n log n) | O(1) | ❌ | TopK / 优先队列 |
| 计数 | O(n+k) | O(k) | ✅ | 数字范围有限（年龄、分数）|
| 桶排 | O(n+k) | O(n+k) | ✅ | 数据均匀分布 |
| Timsort | O(n log n) | O(n) | ✅ | Python/Java 默认，对部分有序数据 O(n) |

**TopK 经典题**：N 个数取最大 K 个。
- 全排序 O(N log N) ❌ 浪费
- 堆 O(N log K) ✅
- 快速选择 O(N) 平均 ✅✅（不需要全排序，只要找第 K 大）

```python
import heapq
def top_k(nums, k):
    # 维护小根堆，堆顶是当前 K 个里最小的
    heap = []
    for n in nums:
        if len(heap) < k:
            heapq.heappush(heap, n)
        elif n > heap[0]:
            heapq.heapreplace(heap, n)
    return heap
```

## 二分搜索：易写难精

**最大坑**：边界条件。永远盯紧三件事：
1. 区间是 `[l, r]` 还是 `[l, r)`
2. `mid = (l + r) // 2` 还是 `(l + r + 1) // 2`
3. 收缩条件 `l = mid` 还是 `l = mid + 1`

```python
# 版本 1：找 target 第一次出现位置
def lower_bound(nums, target):
    l, r = 0, len(nums)  # [l, r)
    while l < r:
        mid = (l + r) // 2
        if nums[mid] < target:
            l = mid + 1
        else:
            r = mid
    return l  # 不存在时返回插入点

# 版本 2：旋转数组找最小（[4,5,6,7,0,1,2]）
def find_min(nums):
    l, r = 0, len(nums) - 1
    while l < r:
        mid = (l + r) // 2
        if nums[mid] > nums[r]:
            l = mid + 1
        else:
            r = mid
    return nums[l]
```

**进阶**：二分答案。"是否能在 X 时间内运完所有包裹"这种判定题，对 X 二分。

## DFS / BFS：图与树的双子星

```python
# DFS 递归 / 迭代
def dfs(graph, start, visited=None):
    if visited is None: visited = set()
    visited.add(start)
    for nb in graph[start]:
        if nb not in visited:
            dfs(graph, nb, visited)

# BFS 永远用队列
from collections import deque
def bfs(graph, start):
    visited = {start}
    q = deque([start])
    while q:
        node = q.popleft()
        for nb in graph[node]:
            if nb not in visited:
                visited.add(nb)
                q.append(nb)
```

**何时用哪个**：
- DFS：找路径、连通性、拓扑排序、回溯
- BFS：最短路径（无权图）、层次遍历、最少操作数
- 双向 BFS：单词接龙类题，从起点终点两边搜，相遇即终止

## 动态规划：从 O(2^n) 到 O(n²)

DP 三步思考：
1. **定义状态** —— `dp[i]` 是什么含义
2. **找转移方程** —— `dp[i]` 由哪些前置状态推出
3. **初始条件 + 边界** —— `dp[0]` / `dp[1]` 怎么填

经典 DP 模板：

```python
# 1. 一维：爬楼梯（每次 1 或 2 步）
def climb(n):
    if n <= 2: return n
    a, b = 1, 2
    for _ in range(3, n+1):
        a, b = b, a + b
    return b

# 2. 二维：编辑距离（word1 -> word2 最少操作）
def edit_distance(s, t):
    m, n = len(s), len(t)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0] = i
    for j in range(n+1): dp[0][j] = j
    for i in range(1, m+1):
        for j in range(1, n+1):
            if s[i-1] == t[j-1]:
                dp[i][j] = dp[i-1][j-1]
            else:
                dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
    return dp[m][n]

# 3. 背包：0-1 背包
def knapsack(weights, values, W):
    n = len(weights)
    dp = [0]*(W+1)
    for i in range(n):
        # 反向遍历避免一个物品用多次
        for w in range(W, weights[i]-1, -1):
            dp[w] = max(dp[w], dp[w-weights[i]] + values[i])
    return dp[W]
```

**常见 DP 题型**：
- 一维：爬楼梯、打家劫舍、买卖股票
- 二维：最长公共子序列（LCS）、编辑距离、不同路径
- 区间：戳气球、合并石头
- 背包：0-1 / 完全 / 多重 / 二维费用
- 状态压缩：旅行商问题、棋盘覆盖

## 双指针 / 滑动窗口

90% 数组/字符串题能用。

```python
# 滑动窗口：最长无重复子串
def length_of_longest_substring(s):
    char_idx = {}
    left = 0
    max_len = 0
    for right, ch in enumerate(s):
        if ch in char_idx and char_idx[ch] >= left:
            left = char_idx[ch] + 1
        char_idx[ch] = right
        max_len = max(max_len, right - left + 1)
    return max_len

# 双指针：3 数之和
def three_sum(nums):
    nums.sort()
    res = []
    for i, a in enumerate(nums[:-2]):
        if i > 0 and a == nums[i-1]: continue
        l, r = i+1, len(nums)-1
        while l < r:
            s = a + nums[l] + nums[r]
            if s < 0: l += 1
            elif s > 0: r -= 1
            else:
                res.append([a, nums[l], nums[r]])
                while l < r and nums[l] == nums[l+1]: l += 1
                while l < r and nums[r] == nums[r-1]: r -= 1
                l += 1; r -= 1
    return res
```

## 贪心：局部最优 → 全局最优

不是所有问题都能贪心。两个特征：
1. **贪心选择性质** —— 每步局部最优能导出全局最优
2. **最优子结构** —— 子问题最优解构成大问题最优解

```python
# 跳跃游戏：最大覆盖范围
def can_jump(nums):
    farthest = 0
    for i, n in enumerate(nums):
        if i > farthest: return False
        farthest = max(farthest, i + n)
    return True

# 区间调度：选最多不重叠区间
def max_non_overlap(intervals):
    intervals.sort(key=lambda x: x[1])  # 按结束时间排
    end = -float('inf'); count = 0
    for s, e in intervals:
        if s >= end:
            count += 1; end = e
    return count
```

## 复杂度速查

| 复杂度 | 1 秒可处理规模 |
|---|---|
| O(1) | 任意 |
| O(log n) | 任意 |
| O(n) | 10^7 |
| O(n log n) | 10^6 |
| O(n²) | 10^4 |
| O(n³) | 500 |
| O(2^n) | 25 |
| O(n!) | 11 |

看到 n = 10^5 就排除 O(n²)，看到 n = 10^9 就排除 O(n)。

## 学习路线

1. **背模板** —— 上面 5-6 类题型每类背 2 题模板，要能默写
2. **刷 100 题 LeetCode** —— Hot 100 + 剑指 Offer，按主题不要按顺序
3. **复习** —— 一周后再做一遍同样的题，看是否秒解
4. **总结** —— 自己整理一份"题型 → 解法"对照表

时间紧的话，**先刷动态规划 + 二分 + DFS/BFS** 这三类，覆盖面试 60%+。
