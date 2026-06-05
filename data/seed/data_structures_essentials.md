# 关键数据结构：选对结构等于解一半

## 选错的代价

同一个"统计单词频率"任务：
- 用 `list` 遍历：O(N²)，10万词跑 30 秒
- 用 `dict`：O(N)，10万词跑 0.05 秒

**写代码前先问：访问模式是什么？** 然后选数据结构。

## 数组 / 列表

| 操作 | 时间 |
|---|---|
| 按索引访问 | O(1) |
| 末尾追加 | 平均 O(1)，扩容时 O(n) |
| 中间插入/删除 | O(n) |
| 查找元素 | O(n) |

**Python list 是动态数组**：底层指针数组 + 容量翻倍策略。`list.pop()` 末尾 O(1)，`list.pop(0)` 头部 O(n)。要双端高效用 `collections.deque`。

## 链表

```
[1] -> [2] -> [3] -> None
```

| 操作 | 链表 | 数组 |
|---|---|---|
| 头部插入 | O(1) | O(n) |
| 尾部插入（已知 tail） | O(1) | O(1) |
| 中间插入（已知节点） | O(1) | O(n) |
| 按索引访问 | O(n) | O(1) |
| 内存占用 | 高（指针开销） | 紧凑 |

**实际工程很少用单链表**——内存非连续，缓存不友好。但面试题大量考。

```python
class Node:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

# 反转链表（必背）
def reverse(head):
    prev, curr = None, head
    while curr:
        nxt = curr.next
        curr.next = prev
        prev, curr = curr, nxt
    return prev

# 检测环（快慢指针）
def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow == fast: return True
    return False
```

## 哈希表（dict / set）

平均 O(1) 增删查。Python `dict` 底层是开放寻址哈希表。

**经典用法**：
```python
# 1. 计数（Counter 是 dict 子类）
from collections import Counter
counts = Counter("abracadabra")
# Counter({'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1})

# 2. 两数之和：O(n) 用空间换时间
def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return [seen[target - n], i]
        seen[n] = i

# 3. 去重保序（dict 1.7+ 保序）
unique_ordered = list(dict.fromkeys([3, 1, 2, 1, 3, 4]))  # [3,1,2,4]
```

**坑**：dict key 必须 hashable。list 不行（可变），tuple 行（不可变）。

## 栈 / 队列

栈 LIFO，队列 FIFO。Python 用 `list`（栈）或 `deque`（队列）。

**栈经典**：
- 括号匹配
- 后缀表达式求值
- 单调栈（next greater element）
- DFS 迭代版

```python
# 单调栈：每天的下一个更高温度
def daily_temperatures(temps):
    res = [0] * len(temps)
    stack = []  # 存索引
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            res[j] = i - j
        stack.append(i)
    return res
```

**队列经典**：BFS、滑动窗口、生产者-消费者。

## 堆 / 优先队列

Python `heapq` 是小根堆。

| 操作 | 时间 |
|---|---|
| push | O(log n) |
| pop | O(log n) |
| top（读最小）| O(1) |
| heapify（建堆）| O(n) |

```python
import heapq

# TopK 大：用小根堆维护 K 个元素
def top_k_largest(nums, k):
    heap = nums[:k]
    heapq.heapify(heap)
    for n in nums[k:]:
        if n > heap[0]:
            heapq.heapreplace(heap, n)
    return heap

# 大根堆：负数 trick
heap = []
heapq.heappush(heap, -val)  # 入堆
big = -heap[0]  # 取出
```

## 树

二叉树最常考。每个节点最多 2 个子节点。

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

# 遍历四件套（必背）
def inorder(root):  # 中序：左→根→右
    if not root: return
    inorder(root.left)
    print(root.val)
    inorder(root.right)

# BST 中序遍历得到升序序列
# 利用这个性质做：第 K 小元素、验证 BST

# 层序（BFS）
def level_order(root):
    if not root: return []
    res, q = [], [root]
    while q:
        level = []
        for _ in range(len(q)):
            node = q.pop(0)
            level.append(node.val)
            if node.left: q.append(node.left)
            if node.right: q.append(node.right)
        res.append(level)
    return res
```

**二叉搜索树（BST）**：左 < 根 < 右。查找 / 插入 / 删除平均 O(log n)，最坏 O(n)（退化成链）。

**平衡 BST**：AVL / 红黑树 / B+ 树。Java `TreeMap` / C++ `std::map` 是红黑树；MySQL InnoDB 用 B+ 树（高扇出适合磁盘）。

## 图

两种存储方式：

```python
# 邻接表（稀疏图常用）
graph = {
    'A': ['B', 'C'],
    'B': ['A', 'D'],
    'C': ['A'],
    'D': ['B']
}

# 邻接矩阵（稠密图 / 顶点少）
matrix = [
    [0, 1, 1, 0],
    [1, 0, 0, 1],
    [1, 0, 0, 0],
    [0, 1, 0, 0],
]
```

**经典算法**：
- 拓扑排序（DAG，比如学习路径）
- Dijkstra（带权最短路）
- Floyd-Warshall（全源最短路）
- Union-Find（并查集，连通性）
- Tarjan（强连通分量）

```python
# 拓扑排序（Kahn 算法，BFS 风格）
from collections import deque
def topo_sort(graph, n):
    indeg = [0] * n
    for u in graph:
        for v in graph[u]:
            indeg[v] += 1
    q = deque([i for i in range(n) if indeg[i] == 0])
    res = []
    while q:
        u = q.popleft()
        res.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return res if len(res) == n else None  # 有环返回 None
```

**并查集**：判断连通分量、Kruskal 最小生成树、动态连通性。

```python
class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # 路径压缩
        return self.parent[x]
    def union(self, x, y):
        px, py = self.find(x), self.find(y)
        if px == py: return False
        if self.rank[px] < self.rank[py]: px, py = py, px
        self.parent[py] = px
        if self.rank[px] == self.rank[py]: self.rank[px] += 1
        return True
```

## Trie（前缀树）

字符串前缀匹配的利器。自动补全、IP 路由、敏感词过滤。

```python
class Trie:
    def __init__(self):
        self.root = {}
    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node['$'] = True  # 结束标记
    def search(self, word):
        node = self.root
        for ch in word:
            if ch not in node: return False
            node = node[ch]
        return '$' in node
    def starts_with(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node: return False
            node = node[ch]
        return True
```

## LRU Cache

OrderedDict + 移动到末尾，O(1) 实现。

```python
from collections import OrderedDict
class LRUCache:
    def __init__(self, capacity):
        self.cache = OrderedDict()
        self.cap = capacity
    def get(self, key):
        if key not in self.cache: return -1
        self.cache.move_to_end(key)
        return self.cache[key]
    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.cap:
            self.cache.popitem(last=False)
```

## 选型决策表

| 需求 | 选什么 |
|---|---|
| 顺序访问 + 末尾增删 | list / deque |
| 中间频繁增删 | linked list |
| 唯一性判断 | set |
| key→value 映射 | dict |
| 永远拿最小/最大 | heap |
| 找最近使用 | LRU (OrderedDict) |
| 前缀匹配 | Trie |
| 范围查询 | BST / SegmentTree |
| 不相交集合合并 | Union-Find |
| 区间最值 | SegmentTree / SparseTable |

记住：**不是哪个高级用哪个，是哪个匹配访问模式用哪个**。`dict` 99% 时候够用。
