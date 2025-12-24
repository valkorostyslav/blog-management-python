from django.db import models

from posts.models import Post


class Comment(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    body = models.TextField()
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE, related_name="comments", db_column="post_id"
    )

    class Meta:
        db_table = "comments"

    def __str__(self):
        return f"Comment by {self.name} on {self.post.title}"
