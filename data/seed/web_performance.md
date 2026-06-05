# Web 性能优化：从加载到交互

## Core Web Vitals

| 指标 | 衡量 | Good |
|------|------|------|
| LCP (Largest Contentful Paint) | 加载 | < 2.5s |
| FID (First Input Delay) | 交互 | < 100ms |
| CLS (Cumulative Layout Shift) | 稳定性 | < 0.1 |
| INP (Interaction to Next Paint) | 响应 | < 200ms |

## 加载优化

```html
<!-- 关键资源预加载 -->
<link rel="preload" href="/fonts/main.woff2" as="font" crossorigin>

<!-- DNS 预解析 -->
<link rel="dns-prefetch" href="//api.example.com">

<!-- 预连接 -->
<link rel="preconnect" href="https://cdn.example.com">
```

## 图片优化
- 用 WebP/AVIF 格式
- 响应式图片：srcset + sizes
- 懒加载：`loading="lazy"`
- 合理压缩：质量 80-85%
- 用 CDN

## JavaScript 优化
- Code Splitting: `import()` 动态导入
- Tree Shaking: ESM 模块 + 生产构建
- 延迟非关键 JS: `defer` / `async`
- Bundle 分析: webpack-bundle-analyzer
- 避免长任务 (>50ms) 阻塞主线程

## CSS 优化
- 避免 `* { }` 通配选择器
- 减少重排：transform/opacity 替代 width/left
- `content-visibility: auto` 延迟不可见区域渲染
- 关键 CSS 内联到 `<head>`
