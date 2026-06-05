# Spring Boot 核心：Java 企业级标准

## Spring Boot 特性
- 自动配置 (Auto Configuration)
- 内嵌 Tomcat/Jetty/Undertow
- Starter 依赖一键引入
- Actuator 生产就绪
- Spring 全家桶统一集成

## 基础 Web 应用

```java
@RestController
@RequestMapping("/api/users")
public class UserController {

    @Autowired
    private UserService userService;

    @GetMapping("/{id}")
    public ResponseEntity<User> getUser(@PathVariable Long id) {
        return userService.findById(id)
            .map(ResponseEntity::ok)
            .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping
    public User createUser(@Valid @RequestBody User user) {
        return userService.save(user);
    }
}
```

## Spring Data JPA

```java
@Entity
@Table(name = "users")
public class User {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String name;

    @Column(unique = true)
    private String email;
}

public interface UserRepository
    extends JpaRepository<User, Long> {
    Optional<User> findByEmail(String email);
}
```

## 常用注解

| 注解 | 用途 |
|------|------|
| `@Autowired` | 依赖注入 |
| `@Transactional` | 事务管理 |
| `@Scheduled` | 定时任务 |
| `@Async` | 异步执行 |
| `@Cacheable` | 缓存结果 |
| `@Validated` | 参数校验 |
| `@ControllerAdvice` | 全局异常处理 |
| `@Configuration` | 配置类 |
