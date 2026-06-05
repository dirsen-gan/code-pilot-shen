# TypeScript 核心：给 JS 装上类型系统

## 为什么用 TS
- 编译期发现类型错误
- 更好的 IDE 智能提示
- 大型项目可维护性高
- 是 JS 的超集，渐进式采用

## 基础类型

```typescript
let name: string = "Alice";
let age: number = 25;
let isStudent: boolean = true;
let hobbies: string[] = ["coding", "reading"];
let tuple: [string, number] = ["Alice", 25];

// 联合类型
let status: "idle" | "loading" | "error" = "idle";

// 接口
interface User {
  id: number;
  name: string;
  email?: string; // 可选
}
```

## 泛型

```typescript
function first<T>(arr: T[]): T | undefined {
  return arr[0];
}

interface ApiResponse<T> {
  data: T;
  code: number;
  message: string;
}
```

## 工具类型
| 类型 | 作用 |
|------|------|
| `Partial<T>` | 所有属性可选 |
| `Required<T>` | 所有属性必填 |
| `Pick<T, K>` | 选取部分属性 |
| `Omit<T, K>` | 排除部分属性 |
| `Record<K, V>` | 构造对象类型 |

## 最佳实践
- 开启 strict 模式
- 避免 any，优先使用 unknown
- 用 type 还是 interface 看场景（对象形状用 interface，联合类型用 type）
- 善用泛型约束 `<T extends User>`
