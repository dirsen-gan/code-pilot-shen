# Angular 核心：企业级前端框架

## Angular 设计理念
- 大而全的一站式方案
- TypeScript 第一公民
- 依赖注入 (Dependency Injection)
- RxJS 响应式编程
- 模块化架构

## 组件

```typescript
@Component({
  selector: 'app-user',
  template: `
    <div>
      <h2>{{ user.name }}</h2>
      <button (click)="edit()">Edit</button>
    </div>
  `,
  styles: [`
    h2 { color: #333; }
  `]
})
export class UserComponent implements OnInit {
  @Input() user!: User;
  @Output() edited = new EventEmitter<User>();

  constructor(private userService: UserService) {}

  ngOnInit() {
    // 组件初始化
  }

  edit() {
    this.edited.emit(this.user);
  }
}
```

## RxJS 数据处理

```typescript
// 搜索 debounce
this.searchControl.valueChanges.pipe(
  debounceTime(300),
  distinctUntilChanged(),
  switchMap(term => this.api.search(term))
).subscribe(results => this.results = results);
```

## 核心概念

| 概念 | 用途 |
|------|------|
| Module | 组织代码的容器 |
| Component | UI 组件 |
| Service | 可注入的业务逻辑 |
| Pipe | 模板数据转换 |
| Directive | 修改 DOM 行为 |
| Guard | 路由守卫 |
| Interceptor | HTTP 拦截器 |
