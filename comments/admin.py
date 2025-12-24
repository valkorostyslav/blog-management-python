from django.contrib import admin

from comments.models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "email", "post"]
    search_fields = ["name", "email", "body"]
    list_filter = ["post"]
