# 响应式设计核心：一套代码适配所有屏幕

## 核心原则
- 移动优先（Mobile First）
- 流式布局 + 弹性媒体
- 断点 (Breakpoints) 而非具体设备

## CSS 媒体查询

```css
/* 移动优先：基础样式针对小屏 */
.container { padding: 1rem; }

/* 平板 */
@media (min-width: 768px) {
  .container { padding: 2rem; }
}

/* 桌面 */
@media (min-width: 1024px) {
  .container { max-width: 1200px; margin: 0 auto; }
}
```

## 响应式图片

```html
<picture>
  <source srcset="hero-desktop.webp" media="(min-width: 768px)">
  <source srcset="hero-tablet.webp" media="(min-width: 480px)">
  <img src="hero-mobile.webp" alt="Hero" loading="lazy">
</picture>

<!-- srcset + sizes -->
<img src="photo-400.jpg"
     srcset="photo-400.jpg 400w, photo-800.jpg 800w, photo-1200.jpg 1200w"
     sizes="(max-width: 600px) 100vw, 50vw"
     alt="Photo">
```

## 常见断点

| 断点 | 设备 |
|------|------|
| < 480px | 小手机 |
| 480px - 768px | 大手机/小平板 |
| 768px - 1024px | 平板 |
| 1024px - 1440px | 笔记本 |
| > 1440px | 大桌面 |

## 关键 Checklist
- viewport meta 标签 `<meta name="viewport" content="width=device-width, initial-scale=1">`
- 可点击元素最小 44x44px
- 文本 16px 以上，移动端不缩放
- 不要水平滚动条
- 用相对单位（em/rem/vw/vh/%）
