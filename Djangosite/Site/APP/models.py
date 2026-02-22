from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User

class Settlement(models.Model):
    """Модель для поселка (Заповедное или Колосок)"""
    name = models.CharField('Название поселка', max_length=100)
    slug = models.SlugField('URL-идентификатор', unique=True, help_text='Например: zapovednoe или kolosok')
    short_description = models.TextField('Краткое описание (для главной)', blank=True)
    full_description = models.TextField('Полное описание', blank=True)
    main_image = models.ImageField('Главное фото', upload_to='settlements/', blank=True, null=True)
    
    # Инфраструктура (можно вынести в отдельную модель, но для простоты оставим здесь)
    infrastructure = models.TextField('Инфраструктура (дороги, свет, вода и т.д.)', blank=True)
    
    # Контакты
    address = models.CharField('Адрес', max_length=255, blank=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    email = models.EmailField('Email', blank=True)
    map_link = models.CharField('Ссылка на карту (iframe)', max_length=500, blank=True, 
                                help_text='Код для вставки карты (например, Яндекс.Карты)')
    
    # Документы (общая информация)
    charter = models.FileField('Устав', upload_to='docs/', blank=True, null=True)
    regulations = models.FileField('Положения', upload_to='docs/', blank=True, null=True)
    
    class Meta:
        verbose_name = 'Поселок'
        verbose_name_plural = 'Поселки'
        
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('settlement_detail', kwargs={'settlement_slug': self.slug})


class News(models.Model):
    """Новости и объявления"""
    title = models.CharField('Заголовок', max_length=200)
    content = models.TextField('Содержание')
    created_at = models.DateTimeField('Дата публикации', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    is_published = models.BooleanField('Опубликовано', default=True)
    
    # Связь с поселком
    settlement = models.ForeignKey(Settlement, on_delete=models.CASCADE, 
                                  verbose_name='Поселок', related_name='news')
    
    # Опционально: изображение для новости
    image = models.ImageField('Изображение', upload_to='news/', blank=True, null=True)
    
    class Meta:
        verbose_name = 'Новость'
        verbose_name_plural = 'Новости'
        ordering = ['-created_at']  # Сначала новые
        
    def __str__(self):
        return f"{self.settlement.name}: {self.title}"


class Parcel(models.Model):
    """Земельные участки"""
    STATUS_CHOICES = [
        ('available', 'Доступен'),
        ('reserved', 'Забронирован'),
        ('sold', 'Продан'),
    ]
    
    parcel_number = models.CharField('Номер участка', max_length=20)
    area = models.DecimalField('Площадь (соток)', max_digits=6, decimal_places=2)
    price = models.DecimalField('Цена', max_digits=12, decimal_places=2, blank=True, null=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='available')
    description = models.TextField('Описание', blank=True)
    
    # Связь с поселком
    settlement = models.ForeignKey(Settlement, on_delete=models.CASCADE, 
                                  verbose_name='Поселок', related_name='parcels')
    
    # Координаты для карты (можно добавить позже)
    latitude = models.FloatField('Широта', blank=True, null=True)
    longitude = models.FloatField('Долгота', blank=True, null=True)
    
    class Meta:
        verbose_name = 'Участок'
        verbose_name_plural = 'Участки'
        ordering = ['parcel_number']
        
    def __str__(self):
        return f"{self.settlement.name} - Участок №{self.parcel_number}"


class ParcelImage(models.Model):
    """Изображения участка (галерея)"""
    parcel = models.ForeignKey(Parcel, on_delete=models.CASCADE, 
                              related_name='images', verbose_name='Участок')
    image = models.ImageField('Изображение', upload_to='parcels/')
    caption = models.CharField('Подпись', max_length=255, blank=True)
    
    class Meta:
        verbose_name = 'Изображение участка'
        verbose_name_plural = 'Изображения участков'


class Document(models.Model):
    """Документы (для раздела Документы)"""
    ROLE_CHOICES = [
        ('guest', 'Гости (все)'),
        ('resident', 'Жители поселка'),
    ]
    
    title = models.CharField('Название документа', max_length=255)
    file = models.FileField('Файл', upload_to='docs/')
    uploaded_at = models.DateTimeField('Дата загрузки', auto_now_add=True)
    
    # Связь с поселком
    settlement = models.ForeignKey(Settlement, on_delete=models.CASCADE, 
                                  verbose_name='Поселок', related_name='documents')
    
    # Доступность документа
    access_level = models.CharField('Уровень доступа', max_length=20, 
                                   choices=ROLE_CHOICES, default='guest')
    
    class Meta:
        verbose_name = 'Документ'
        verbose_name_plural = 'Документы'
        
    def __str__(self):
        return f"{self.settlement.name}: {self.title}"


class GalleryImage(models.Model):
    """Фотографии для галереи"""
    title = models.CharField('Название', max_length=255, blank=True)
    image = models.ImageField('Изображение', upload_to='gallery/')
    uploaded_at = models.DateTimeField('Дата загрузки', auto_now_add=True)
    
    # Связь с поселком
    settlement = models.ForeignKey(Settlement, on_delete=models.CASCADE, 
                                  verbose_name='Поселок', related_name='gallery_images')
    
    class Meta:
        verbose_name = 'Изображение галереи'
        verbose_name_plural = 'Изображения галереи'
        ordering = ['-uploaded_at']
        
    def __str__(self):
        return f"{self.settlement.name}: {self.title or 'Без названия'}"