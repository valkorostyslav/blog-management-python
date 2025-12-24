from django.contrib import admin

from users.models import Role, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["id", "username", "email", "name"]
    search_fields = ["username", "email", "name"]
    filter_horizontal = ["roles"]


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ["id", "name"]
    search_fields = ["name"]
