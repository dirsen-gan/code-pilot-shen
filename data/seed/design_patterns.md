# 设计模式核心：被验证过的解决方案

## GoF 23 种模式分类

| 类别 | 模式 |
|------|------|
| 创建型 | Factory, Abstract Factory, Builder, Prototype, Singleton |
| 结构型 | Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy |
| 行为型 | Observer, Strategy, Command, State, Template, Visitor, etc. |

## 最常用的几个

### Factory Method
```python
class Animal: pass
class Dog(Animal): pass
class Cat(Animal): pass

def create_animal(kind: str) -> Animal:
    return {"dog": Dog, "cat": Cat}[kind]()
```

### Strategy（策略模式）
```python
class PaymentStrategy:
    def pay(self, amount): pass

class Alipay(PaymentStrategy):
    def pay(self, amount): print(f"AliPay: {amount}")

class WeChat(PaymentStrategy):
    def pay(self, amount): print(f"WeChat: {amount}")
```

### Decorator
```python
def log_call(func):
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@log_call
def get_user(id): pass
```

## 模式不是教条
- 先写简单代码，需要时才引入模式
- 模式是为了降低复杂度，不是为了炫耀
- Python 中很多模式被语言特性简化（装饰器、迭代器、上下文管理器）
