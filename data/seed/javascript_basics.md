# JavaScript 核心：从浏览器到全栈

## 为什么学 JS
- 浏览器唯一原生语言
- Node.js 让 JS 可以写后端
- 生态最大（npm 200 万+ 包）
- 前端框架（React/Vue/Angular）基石

## 基础语法

```javascript
// 变量声明
let name = "Alice";
const PI = 3.14159;
var oldStyle = "avoid"; // 尽量不用 var

// 箭头函数
const add = (a, b) => a + b;

// 模板字符串
console.log(`Hello ${name}`);
```

## 异步编程

```javascript
// Promise
fetch("/api/data")
  .then(res => res.json())
  .then(data => console.log(data))
  .catch(err => console.error(err));

// async/await (推荐)
async function getData() {
  try {
    const res = await fetch("/api/data");
    return await res.json();
  } catch (err) {
    console.error(err);
  }
}
```

## 常见坑
| 坑 | 原因 | 解法 |
|---|---|---|
| `this` 指向 | 普通函数 this 动态绑定 | 用箭头函数 |
| `==` vs `===` | 类型转换 | 永远用 `===` |
| 变量提升 | var 提升到顶部 | 用 let/const |
| NaN !== NaN | JS 特性 | 用 Number.isNaN() |

## ES6+ 常用特性
- 解构赋值 `const {name, age} = user`
- 展开运算符 `[...arr, newItem]`
- 可选链 `user?.address?.city`
- Promise.all / Promise.race
- 模块 import/export
