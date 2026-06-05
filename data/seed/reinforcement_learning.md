# 强化学习核心：让智能体学会决策

## 基本框架

```
状态 S → Agent → 动作 A → 环境 → 奖励 R + 新状态 S'
```

## 关键概念

| 概念 | 定义 |
|------|------|
| State | 环境当前状态 |
| Action | Agent 可执行的动作 |
| Reward | 即时反馈 |
| Policy π(a|s) | 给定状态下选择动作的策略 |
| Value V(s) | 从状态 s 开始的期望累积奖励 |
| Q-value Q(s,a) | 从 (s,a) 开始的期望累积奖励 |

## 算法分类

| 类别 | 代表算法 | 特点 |
|------|---------|------|
| 值函数方法 | DQN, Double DQN | 学 Q 值再选 action |
| 策略梯度 | REINFORCE, PPO | 直接学策略 |
| Actor-Critic | A2C, A3C, SAC | 结合两者 |
| Model-based | AlphaZero | 有环境模型 |

## PPO (Proximal Policy Optimization)

OpenAI 默认 RL 算法，稳定高效：

```python
# PPO 核心思想：限制每一步的策略更新幅度
ratio = new_policy_probs / old_policy_probs
clipped_ratio = clip(ratio, 1-epsilon, 1+epsilon)
loss = -min(ratio * advantage, clipped_ratio * advantage)
```
