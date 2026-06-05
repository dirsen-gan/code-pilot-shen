# PWA 核心：让 Web 像原生 App

## PWA 三要素
- **HTTPS**：必须（localhost 除外）
- **Service Worker**：离线缓存 + 后台同步
- **Web App Manifest**：添加到主屏幕

## Service Worker

```javascript
// 注册
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw.js');
}

// sw.js - 安装 + 缓存
const CACHE = 'v1';
self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE).then(cache =>
      cache.addAll(['/', '/styles.css', '/app.js'])
    )
  );
});

// 拦截请求
self.addEventListener('fetch', e => {
  e.respondWith(
    caches.match(e.request).then(cached => {
      const fetched = fetch(e.request).then(res => {
        caches.open(CACHE).then(c => c.put(e.request, res.clone()));
        return res;
      });
      return cached || fetched;
    })
  );
});
```

## Manifest

```json
{
  "name": "Code Pilot",
  "short_name": "CodePilot",
  "start_url": "/",
  "display": "standalone",
  "icons": [
    { "src": "/icon-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/icon-512.png", "sizes": "512x512", "type": "image/png" }
  ],
  "theme_color": "#14C94A",
  "background_color": "#FFFFFF"
}
```

## 缓存策略

| 策略 | 模式 | 适合 |
|------|------|------|
| Cache First | 先缓存，没有再网络 | 静态资源 |
| Network First | 先网络，失败用缓存 | API 数据 |
| Stale While Revalidate | 缓存立刻返回，后台更新 | 频繁更新内容 |
| Network Only | 只用网络 | 实时数据 |
