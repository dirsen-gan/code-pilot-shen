# HTML & CSS 深入：现代布局与语义化

## HTML5 语义化

```html
<header>
  <nav>
    <ul>
      <li><a href="/">Home</a></li>
    </ul>
  </nav>
</header>
<main>
  <article>
    <h1>Article Title</h1>
    <section>
      <h2>Section</h2>
      <p>Content</p>
    </section>
  </article>
</main>
<footer>&copy; 2026</footer>
```

## CSS 现代布局

```css
/* Flexbox */
.container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

/* Grid */
.grid-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
}
```

## CSS 变量和主题

```css
:root {
  --color-primary: #14C94A;
  --color-text: #1a1a1a;
  --radius: 8px;
}

.btn {
  background: var(--color-primary);
  border-radius: var(--radius);
}

/* 暗色模式 */
@media (prefers-color-scheme: dark) {
  :root {
    --color-text: #f5f5f5;
  }
}
```

## 性能优化
- 关键 CSS 内联，其余异步加载
- `content-visibility: auto` 延迟渲染
- 图片用 `loading="lazy"`
- 避免 CSS `@import`
- 使用 `will-change` 提示浏览器
