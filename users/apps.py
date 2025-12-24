from django.apps import AppConfig
from django.db.models.signals import post_migrate


def create_roles(sender, **kwargs):
    from users.models import Role

    Role.objects.get_or_create(name="ROLE_ADMIN")
    Role.objects.get_or_create(name="ROLE_USER")


class UsersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "users"

    def ready(self):
        post_migrate.connect(create_roles, sender=self)
