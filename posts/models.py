from django.db import models

from categories.models import Category


class Post(models.Model):
    title = models.CharField(max_length=255, unique=True)
    description = models.TextField()
    content = models.TextField()
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="posts", db_column="category_id"
    )

    class Meta:
        db_table = "posts"

    def __str__(self):
        return self.title
