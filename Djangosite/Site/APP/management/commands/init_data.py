from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from APP.models import Settlement

class Command(BaseCommand):
    help = 'Инициализация начальных данных'

    def handle(self, *args, **options):
        # Создаем группы
        groups = ['Администраторы', 'Председатели', 'Жители']
        for group_name in groups:
            group, created = Group.objects.get_or_create(name=group_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Создана группа: {group_name}'))
            else:
                self.stdout.write(f'Группа уже существует: {group_name}')
        
        # Создаем суперпользователя, если его нет
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Создан суперпользователь: admin/admin123'))
        else:
            self.stdout.write('Суперпользователь уже существует')
        
        # Проверяем наличие поселков
        settlements_count = Settlement.objects.count()
        self.stdout.write(self.style.SUCCESS(f'Всего поселков в базе: {settlements_count}'))
        
        self.stdout.write(self.style.SUCCESS('Инициализация завершена'))