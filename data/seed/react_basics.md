# React 核心：组件化 UI 的行业标准

## React 核心理念
- 声明式 UI
- 组件化开发
- 单向数据流
- Virtual DOM diffing

## 函数组件 + Hooks

```jsx
import { useState, useEffect } from "react";

function UserProfile({ userId }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`/api/users/${userId}`)
      .then(res => res.json())
      .then(data => setUser(data))
      .finally(() => setLoading(false));
  }, [userId]);

  if (loading) return <div>Loading...</div>;
  return <div>{user?.name}</div>;
}
```

## 常用 Hooks

| Hook | 用途 |
|------|------|
| `useState` | 组件状态 |
| `useEffect` | 副作用（数据获取/订阅） |
| `useContext` | 跨层级传数据 |
| `useRef` | DOM 引用/保持可变值 |
| `useMemo` | 缓存计算结果 |
| `useCallback` | 缓存函数引用 |

## 性能优化
- React.memo 避免不必要渲染
- useMemo/useCallback 缓存
- 列表渲染加稳定的 key
- 代码分割 React.lazy + Suspense
- 虚拟列表处理长列表

## 状态管理选择
- 简单：useState + useContext
- 中等：Zustand
- 复杂：Redux Toolkit
- 服务端状态：TanStack Query / SWR
