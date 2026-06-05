# Next.js 核心：React 全栈框架

## 为什么选 Next.js
- 文件系统路由
- SSR / SSG / ISR 开箱即用
- React Server Components
- API Routes 内置后端
- Vercel 一键部署

## App Router

```tsx
// app/page.tsx - 首页
export default async function Home() {
  const posts = await fetch('https://api.example.com/posts', {
    next: { revalidate: 3600 } // ISR: 每小时重验证
  }).then(res => res.json());

  return (
    <main>
      {posts.map(post => (
        <article key={post.id}>
          <h2>{post.title}</h2>
        </article>
      ))}
    </main>
  );
}
```

## 三种渲染策略

| 策略 | 函数 | 适用场景 |
|------|------|---------|
| SSR | `fetch()` 默认 | 实时数据 |
| SSG | `generateStaticParams()` | 静态内容 |
| ISR | `next: { revalidate: N }` | 定期更新 |
| 动态导入 | `dynamic(() => import(...))` | 大组件按需加载 |

## Server Actions (表单)

```tsx
// app/actions.ts
'use server';
import { revalidatePath } from 'next/cache';

export async function createPost(formData: FormData) {
  const title = formData.get('title');
  await db.post.create({ data: { title } });
  revalidatePath('/');
}
```

## 最佳实践
- 优先服务端组件，客户端组件按需使用 `'use client'`
- 图片用 `next/image` 自动优化
- 字体用 `next/font` 消除 FOIT
- 中间件处理鉴权重定向
