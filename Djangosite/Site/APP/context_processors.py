"""
APP/context_processors.py
"""
from django.core.exceptions import ImproperlyConfigured

def settlements_processor(request):
    """
    Добавляет список всех поселков во все шаблоны
    """
    # Импортируем модель внутри функции, чтобы избежать циклического импорта
    try:
        from .models import Settlement
        settlements = Settlement.objects.all()
        return {
            'all_settlements': settlements
        }
    except Exception:
        # Если таблицы еще не созданы или другие проблемы, возвращаем пустой список
        return {
            'all_settlements': []
        }