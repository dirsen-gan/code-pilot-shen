# 机器学习入门：监督学习流程与评估指标

## 监督学习的标准流程

机器学习项目的工程套路（业界 90% 项目都是这个流水线）：

1. **数据收集与探索**：拿数据 → 看分布 → 找异常
2. **特征工程**：清洗、缺失填充、归一化、编码
3. **划分数据集**：训练 / 验证 / 测试 = 60% / 20% / 20%
4. **选模型 + 训练**：从简单到复杂（线性 → 树模型 → 神经网络）
5. **评估指标**：分类看准确率/F1/AUC，回归看 RMSE/MAE
6. **错误分析**：看哪些样本错了，针对性补数据
7. **部署 + 监控**：上线 + 数据漂移监控

## 经典算法五件套（先吃透这五个）

| 算法 | 适用场景 | 优点 | 缺点 |
|---|---|---|---|
| 逻辑回归 | 二分类、可解释 | 速度快、有概率输出 | 只能拟合线性关系 |
| KNN | 小数据、非参数 | 无需训练 | 推理慢、对维度敏感 |
| 决策树 | 可解释、混合类型特征 | 直观、不需归一化 | 易过拟合 |
| 随机森林 | 表格数据首选 | 鲁棒、特征重要性 | 大数据慢 |
| XGBoost / LightGBM | Kaggle 表格赛王者 | 精度高、速度快 | 调参多 |

## 评估指标怎么选

### 分类任务

- **类别均衡 + 关心整体正确率** → Accuracy
- **不均衡 + 关心少数类** → F1 / Precision / Recall
- **关心排序质量（如广告点击）** → AUC

### 回归任务

- **离群点不敏感** → MAE
- **关心大误差** → RMSE
- **百分比误差** → MAPE

### 易错点

- 准确率陷阱：在 99% 负样本的不均衡数据上，全预测负也能 99% 准确率
- 用 train 评估指标做模型选择 → 过拟合
- 测试集泄露 → 上线后效果断崖

## sklearn 五行起步

```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
model = RandomForestClassifier(n_estimators=100).fit(X_train, y_train)
print(classification_report(y_test, model.predict(X_test)))
```

## 常见误区

- 直接上深度学习：表格数据 90% 还是 XGBoost 占优
- 忽略 baseline：先跑逻辑回归，复杂模型至少要打过它
- 不做交叉验证：单次 split 结果不稳定
- 用准确率衡量不均衡分类：80% 类别比例下，全预测多数类就 80%
