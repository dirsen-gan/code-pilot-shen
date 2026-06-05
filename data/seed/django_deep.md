# Django 深入：Python Web 全家桶

## Django 架构
- MVT (Model-View-Template)
- 内置 ORM、Admin、Auth、Form、Session
- Batteries-included 哲学
- DRF (Django REST Framework) 是 Python API 标准

## Django REST Framework

```python
# models.py
from django.db import models
class Article(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

# serializers.py
class ArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = '__all__'

# views.py (ViewSet)
class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all()
    serializer_class = ArticleSerializer

# urls.py
router = DefaultRouter()
router.register(r'articles', ArticleViewSet)
```

## Django ORM 常用查询

```python
# 链式查询：惰性求值，有需要时才执行 SQL
articles = Article.objects.filter(
    status='published'
).exclude(
    author__isnull=True
).select_related('author').order_by('-created_at')[:10]

# 聚合
from django.db.models import Count, Avg
Author.objects.annotate(article_count=Count('articles'))
```

## 常见性能优化
- `select_related()` - JOIN 预加载（ForeignKey）
- `prefetch_related()` - 额外查询预加载（M2M）
- `only()` / `defer()` - 按需取字段
- `QuerySet.iterator()` - 超大结果集流式处理
- `values()` / `values_list()` - 直接取字典/元组
