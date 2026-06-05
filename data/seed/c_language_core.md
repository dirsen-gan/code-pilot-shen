# C 语言核心：用指针和内存理解计算机

## 为什么必须学 C

C 不是因为“古老”才重要，而是因为它把很多高级语言隐藏掉的东西暴露出来：

- 内存是连续地址
- 变量有大小和生命周期
- 指针只是地址
- 字符串本质是字符数组
- 编译和链接是两个阶段
- 程序崩溃通常有明确的内存原因

学 C 的目标：**看懂程序如何贴近机器执行**。

## 编译流程

一个 `.c` 文件变成可执行文件，大致经过：

```
source.c -> 预处理 -> 编译 -> 汇编 -> 链接 -> 可执行文件
```

常用命令：

```bash
gcc main.c -o app
./app
```

拆开看：

```bash
gcc -E main.c -o main.i   # 预处理
gcc -S main.i -o main.s   # 编译成汇编
gcc -c main.s -o main.o   # 汇编成目标文件
gcc main.o -o app         # 链接
```

## 类型和内存大小

| 类型 | 常见大小 | 用途 |
|---|---|---|
| `char` | 1 字节 | 字符 / 小整数 |
| `int` | 4 字节 | 普通整数 |
| `float` | 4 字节 | 单精度浮点 |
| `double` | 8 字节 | 双精度浮点 |
| 指针 | 64 位机器 8 字节 | 保存地址 |

不要死背所有平台大小。工程里用 `sizeof` 验证。

```c
#include <stdio.h>

int main() {
    printf("%zu\n", sizeof(int));
    printf("%zu\n", sizeof(void *));
    return 0;
}
```

## 指针

指针变量保存的是地址。

```c
int x = 10;
int *p = &x;

printf("%d\n", x);   // 值
printf("%p\n", p);   // 地址
printf("%d\n", *p);  // 解引用，取地址里的值
```

三句话记住：

- `&x`：取 x 的地址
- `p`：保存地址
- `*p`：访问这个地址里的值

## 数组和指针的关系

数组名在多数表达式里会退化为首元素指针。

```c
int a[3] = {10, 20, 30};

printf("%d\n", a[0]);
printf("%d\n", *(a + 0));
printf("%d\n", *(a + 1));
```

但数组不是指针：

```c
int a[10];
int *p = a;

printf("%zu\n", sizeof(a)); // 10 * sizeof(int)
printf("%zu\n", sizeof(p)); // 指针大小
```

## 字符串

C 字符串是以 `'\0'` 结尾的字符数组。

```c
char s[] = "hello";
printf("%c\n", s[0]);  // h
printf("%s\n", s);     // hello
```

常见坑：

```c
char s[5] = "hello"; // 错：没有空间放 '\0'
char t[6] = "hello"; // 对
```

字符串处理要特别小心缓冲区大小。`strcpy`、`strcat` 这类函数容易越界，工程中优先使用有长度限制的版本。

## 函数参数传递

C 是值传递。函数拿到的是实参的副本。

```c
void wrong_swap(int a, int b) {
    int tmp = a;
    a = b;
    b = tmp;
}

void swap(int *a, int *b) {
    int tmp = *a;
    *a = *b;
    *b = tmp;
}
```

想让函数修改外部变量，就传地址。

## 结构体

结构体把多个字段组合成一个类型。

```c
typedef struct {
    int id;
    char name[32];
    double score;
} Student;

Student s = {1, "Alice", 95.5};
printf("%s\n", s.name);
```

结构体指针访问字段：

```c
Student *p = &s;
printf("%d\n", p->id);     // 等价于 (*p).id
```

## 动态内存

栈内存自动释放，堆内存手动管理。

```c
#include <stdlib.h>

int *arr = malloc(sizeof(int) * 10);
if (arr == NULL) {
    return 1;
}

arr[0] = 42;
free(arr);
arr = NULL;
```

必须记住：

- `malloc` 后检查是否为 `NULL`
- `malloc` 和 `free` 成对出现
- `free` 后不要继续使用指针
- 不要重复 `free`

## 常见内存错误

| 错误 | 例子 | 后果 |
|---|---|---|
| 越界访问 | `a[10]` 访问长度 10 的数组 | 数据损坏 / 崩溃 |
| 野指针 | 未初始化指针直接解引用 | 未定义行为 |
| 悬空指针 | `free(p)` 后继续用 `p` | 随机崩溃 |
| 内存泄漏 | `malloc` 后忘记 `free` | 长时间运行内存上涨 |
| 栈溢出 | 递归太深 / 局部大数组 | 崩溃 |

调试工具：

```bash
gcc -g -fsanitize=address main.c -o app
./app
```

AddressSanitizer 能快速发现越界、use-after-free 等问题。

## 文件操作

```c
#include <stdio.h>

int main() {
    FILE *fp = fopen("data.txt", "r");
    if (fp == NULL) {
        perror("fopen");
        return 1;
    }

    char line[128];
    while (fgets(line, sizeof(line), fp)) {
        printf("%s", line);
    }

    fclose(fp);
    return 0;
}
```

文件操作要检查返回值。C 不会替你处理错误。

## 头文件和多文件项目

`student.h`：

```c
#ifndef STUDENT_H
#define STUDENT_H

typedef struct {
    int id;
    char name[32];
} Student;

void print_student(Student s);

#endif
```

`student.c`：

```c
#include <stdio.h>
#include "student.h"

void print_student(Student s) {
    printf("%d %s\n", s.id, s.name);
}
```

`main.c`：

```c
#include "student.h"

int main() {
    Student s = {1, "Alice"};
    print_student(s);
    return 0;
}
```

编译：

```bash
gcc main.c student.c -o app
```

## 学习路线

1. 基础语法：变量、分支、循环、函数
2. 数组、字符串、结构体
3. 指针、二级指针、函数指针
4. 动态内存和文件操作
5. 多文件编译、头文件、链接
6. 用 C 实现链表、栈、队列、哈希表
7. 做 mini shell / 简单 HTTP server / KV 存储

学 C 的关键不是写出很花的代码，而是对每一块内存、每一次复制、每一个指针指向哪里都清楚。
