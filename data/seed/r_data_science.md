# R 语言核心：统计与数据的专属语言

## R 的特色
- 统计学家为统计学家设计的语言
- 最强的数据可视化（ggplot2）
- CRAN 生态 20000+ 包
- 数据框 (data.frame/tibble) 是第一公民

## 基础语法

```r
# 赋值
name <- "Alice"
age <- 25

# 向量操作
numbers <- c(1, 2, 3, 4, 5)
mean(numbers)  # 均值
sd(numbers)    # 标准差

# 数据框
df <- data.frame(
  name = c("Alice", "Bob"),
  score = c(85, 92)
)
```

## Tidyverse 生态

```r
library(dplyr)
library(ggplot2)

# dplyr 管道操作
df %>%
  filter(score > 80) %>%
  group_by(class) %>%
  summarise(avg = mean(score))

# ggplot2 可视化
ggplot(df, aes(x = class, y = score)) +
  geom_boxplot() +
  theme_minimal()
```

## R vs Python 数据科学

| 维度 | R | Python |
|------|---|--------|
| 统计建模 | 原生支持，最强 | 需 statsmodels |
| 可视化 | ggplot2 无可匹敌 | matplotlib/seaborn |
| 深度学习 | 较弱 | PyTorch/TF 统治 |
| 数据处理 | dplyr 优雅 | pandas 通用 |
| 生态 | CRAN | PyPI + Conda |

## R 最佳实践
- 用 RStudio IDE
- 项目用 renv 管理依赖
- 用 RMarkdown 写可复现报告
- Shiny 做交互式仪表盘
