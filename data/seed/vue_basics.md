# Vue 3 核心：渐进式前端框架

## Vue 3 特性
- Composition API（更灵活的逻辑复用）
- `<script setup>` 语法糖
- 响应式系统基于 Proxy
- TypeScript 原生支持
- Vite 构建工具

## Composition API

```vue
<script setup>
import { ref, computed, onMounted } from 'vue';

const count = ref(0);
const double = computed(() => count.value * 2);

function increment() {
  count.value++;
}

onMounted(() => {
  console.log('Component mounted');
});
</script>

<template>
  <div>
    <p>Count: {{ count }}</p>
    <p>Double: {{ double }}</p>
    <button @click="increment">+1</button>
  </div>
</template>
```

## 组件通信

| 方式 | 用途 |
|------|------|
| props + emit | 父子组件 |
| provide/inject | 跨层级注入 |
| Pinia Store | 全局状态 |
| Template Refs | 直接 DOM 访问 |

## Vue 生态

```javascript
// Pinia 状态管理
export const useUserStore = defineStore('user', () => {
  const user = ref(null);
  function login(name) { user.value = { name }; }
  return { user, login };
});

// Vue Router
const routes = [
  { path: '/', component: Home },
  { path: '/user/:id', component: User },
];
```

## Vue vs React
| 维度 | Vue | React |
|------|-----|-------|
| 模板 | HTML 模板 | JSX |
| 响应式 | 自动追踪 | 手动声明依赖 |
| 学习曲线 | 更平缓 | 需要理解闭包和 Hooks 规则 |
| 适用场景 | 中小企业、快速开发 | 大厂、复杂应用 |
