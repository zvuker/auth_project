from django.core.management.base import BaseCommand
from auth_app.models import Role, BusinessElement, AccessRule


class Command(BaseCommand):
    def handle(self, *args, **options):
        # роли
        admin = Role.objects.get_or_create(name='admin')[0]
        manager = Role.objects.get_or_create(name='manager')[0]
        user = Role.objects.get_or_create(name='user')[0]
        guest = Role.objects.get_or_create(name='guest')[0]

        # элементы
        users_elem = BusinessElement.objects.get_or_create(name='users')[0]
        products_elem = BusinessElement.objects.get_or_create(name='products')[0]
        orders_elem = BusinessElement.objects.get_or_create(name='orders')[0]
        rules_elem = BusinessElement.objects.get_or_create(name='rules')[0]

        # права для админа
        AccessRule.objects.get_or_create(
            role=admin, element=users_elem,
            read_permission=True, read_all_permission=True,
            create_permission=True, update_all_permission=True, delete_all_permission=True
        )
        AccessRule.objects.get_or_create(
            role=admin, element=products_elem,
            read_all_permission=True, create_permission=True, update_all_permission=True, delete_all_permission=True
        )
        AccessRule.objects.get_or_create(
            role=admin, element=rules_elem,
            read_all_permission=True, create_permission=True, update_all_permission=True, delete_all_permission=True
        )

        # права для обычного пользователя
        AccessRule.objects.get_or_create(
            role=user, element=products_elem,
            read_permission=True, read_all_permission=False,  # может читать только свои? но нет поля owner
            create_permission=True, update_permission=True, delete_permission=True
        )

        self.stdout.write(self.style.SUCCESS('Data loaded'))