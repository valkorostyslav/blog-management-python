from django.contrib import admin

from posts.models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "category"]
    search_fields = ["title", "description", "content"]
    list_filter = ["category"]
