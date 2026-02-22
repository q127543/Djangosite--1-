"""
APP/views.py
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib import messages
from .models import Settlement, News, Parcel, GalleryImage, Document

def redirect_to_zapovednoe(request):
    """Перенаправление на главную поселка Заповедное"""
    return redirect('settlement_main', settlement_slug='zapovednoe')

def settlement_main(request, settlement_slug):
    """Главная страница поселка"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    
    # Получаем последние новости
    latest_news = News.objects.filter(
        settlement=settlement, 
        is_published=True
    ).order_by('-created_at')[:3]
    
    # Получаем несколько участков для превью
    featured_parcels = Parcel.objects.filter(
        settlement=settlement
    ).order_by('?')[:4]  # случайные 4 участка
    
    # Получаем несколько фото для галереи
    gallery_preview = GalleryImage.objects.filter(
        settlement=settlement
    ).order_by('-uploaded_at')[:6]
    
    context = {
        'settlement': settlement,
        'latest_news': latest_news,
        'featured_parcels': featured_parcels,
        'gallery_preview': gallery_preview,
        'active_tab': 'main',
    }
    return render(request, 'main.html', context)

def news_list(request, settlement_slug):
    """Список новостей"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    news_list = News.objects.filter(
        settlement=settlement,
        is_published=True
    ).order_by('-created_at')
    
    # Пагинация
    paginator = Paginator(news_list, 10)
    page = request.GET.get('page')
    news = paginator.get_page(page)
    
    context = {
        'settlement': settlement,
        'news': news,
        'active_tab': 'news',
    }
    return render(request, 'news.html', context)

def news_detail(request, settlement_slug, news_id):
    """Детальная страница новости"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    news_item = get_object_or_404(News, id=news_id, settlement=settlement)
    
    # Получаем предыдущую и следующую новость
    prev_news = News.objects.filter(
        settlement=settlement,
        created_at__lt=news_item.created_at,
        is_published=True
    ).order_by('-created_at').first()
    
    next_news = News.objects.filter(
        settlement=settlement,
        created_at__gt=news_item.created_at,
        is_published=True
    ).order_by('created_at').first()
    
    context = {
        'settlement': settlement,
        'news': news_item,
        'prev_news': prev_news,
        'next_news': next_news,
        'active_tab': 'news',
    }
    return render(request, 'news_detail.html', context)

def parcel_list(request, settlement_slug):
    """Список участков"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    
    # Фильтрация
    parcels = Parcel.objects.filter(settlement=settlement)
    
    # Применяем фильтры из GET-параметров
    status = request.GET.get('status')
    if status:
        parcels = parcels.filter(status=status)
    
    min_price = request.GET.get('min_price')
    if min_price:
        parcels = parcels.filter(price__gte=min_price)
    
    max_price = request.GET.get('max_price')
    if max_price:
        parcels = parcels.filter(price__lte=max_price)
    
    min_area = request.GET.get('min_area')
    if min_area:
        parcels = parcels.filter(area__gte=min_area)
    
    # Пагинация
    paginator = Paginator(parcels, 12)
    page = request.GET.get('page')
    parcels_page = paginator.get_page(page)
    
    # Статистика для фильтров
    status_counts = {
        'available': parcels.filter(status='available').count(),
        'reserved': parcels.filter(status='reserved').count(),
        'sold': parcels.filter(status='sold').count(),
    }
    
    context = {
        'settlement': settlement,
        'parcels': parcels_page,
        'status_counts': status_counts,
        'active_tab': 'parcels',
    }
    return render(request, 'parcels.html', context)

def parcel_detail(request, settlement_slug, parcel_id):
    """Детальная страница участка"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    parcel = get_object_or_404(Parcel, id=parcel_id, settlement=settlement)
    
    # Получаем все изображения участка
    images = parcel.images.all()
    
    context = {
        'settlement': settlement,
        'parcel': parcel,
        'images': images,
        'active_tab': 'parcels',
    }
    return render(request, 'parcel_detail.html', context)

def gallery_list(request, settlement_slug):
    """Галерея"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    images = GalleryImage.objects.filter(settlement=settlement).order_by('-uploaded_at')
    
    # Пагинация
    paginator = Paginator(images, 24)
    page = request.GET.get('page')
    images_page = paginator.get_page(page)
    
    context = {
        'settlement': settlement,
        'images': images_page,
        'active_tab': 'gallery',
    }
    return render(request, 'gallery.html', context)

@login_required
def document_list(request, settlement_slug):
    """Документы (только для авторизованных)"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    
    # Проверяем, имеет ли пользователь доступ к документам этого поселка
    # (упрощенная проверка - админ или любой авторизованный)
    if not request.user.is_staff and not request.user.groups.filter(name__icontains=settlement.name).exists():
        messages.error(request, 'У вас нет доступа к этому разделу')
        return redirect('settlement_main', settlement_slug=settlement_slug)
    
    documents = Document.objects.filter(settlement=settlement).order_by('-uploaded_at')
    
    # Группировка по уровню доступа
    guest_docs = documents.filter(access_level='guest')
    resident_docs = documents.filter(access_level='resident')
    
    context = {
        'settlement': settlement,
        'guest_docs': guest_docs,
        'resident_docs': resident_docs,
        'active_tab': 'documents',
    }
    return render(request, 'documents.html', context)

def contacts(request, settlement_slug):
    """Контакты"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    
    context = {
        'settlement': settlement,
        'active_tab': 'contacts',
    }
    return render(request, 'contacts.html', context)

# Добавьте эти функции в существующий views.py

def about_settlement(request, settlement_slug):
    """Страница 'О поселке'"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    
    context = {
        'settlement': settlement,
        'active_tab': 'about',
    }
    return render(request, 'about.html', context)

def infrastructure(request, settlement_slug):
    """Страница инфраструктуры"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    
    context = {
        'settlement': settlement,
        'active_tab': 'infrastructure',
    }
    return render(request, 'infrastructure.html', context)

def about_settlement(request, settlement_slug):
    """Страница 'О поселке'"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    
    context = {
        'settlement': settlement,
        'active_tab': 'about',
    }
    return render(request, 'about.html', context)

def infrastructure(request, settlement_slug):
    """Страница инфраструктуры"""
    settlement = get_object_or_404(Settlement, slug=settlement_slug)
    
    context = {
        'settlement': settlement,
        'active_tab': 'infrastructure',
    }
    return render(request, 'infrastructure.html', context)