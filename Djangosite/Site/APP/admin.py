from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Settlement, News, Parcel, ParcelImage, 
    Document, GalleryImage
)

class ParcelImageInline(admin.TabularInline):
    model = ParcelImage
    extra = 1
    fields = ['image', 'caption']

@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'phone', 'email']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'address']
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'main_image', 'short_description', 'full_description')
        }),
        ('Инфраструктура', {
            'fields': ('infrastructure',)
        }),
        ('Контакты', {
            'fields': ('address', 'phone', 'email', 'map_link')
        }),
        ('Документы', {
            'fields': ('charter', 'regulations')
        }),
    )

@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ['title', 'settlement', 'created_at', 'is_published']
    list_filter = ['settlement', 'is_published', 'created_at']
    search_fields = ['title', 'content']
    date_hierarchy = 'created_at'
    list_editable = ['is_published']

@admin.register(Parcel)
class ParcelAdmin(admin.ModelAdmin):
    list_display = ['parcel_number', 'settlement', 'area', 'price', 'status', 'image_count']
    list_filter = ['settlement', 'status']
    search_fields = ['parcel_number']
    list_editable = ['status', 'price']
    inlines = [ParcelImageInline]
    
    def image_count(self, obj):
        count = obj.images.count()
        return f"{count} фото"
    image_count.short_description = 'Фото'

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'settlement', 'access_level', 'uploaded_at']
    list_filter = ['settlement', 'access_level']
    search_fields = ['title']

@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['thumbnail', 'title', 'settlement', 'uploaded_at']
    list_filter = ['settlement']
    
    def thumbnail(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: cover;" />', obj.image.url)
        return "Нет фото"
    thumbnail.short_description = 'Превью'

@admin.register(ParcelImage)
class ParcelImageAdmin(admin.ModelAdmin):
    list_display = ['thumbnail', 'parcel', 'caption']
    
    def thumbnail(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: cover;" />', obj.image.url)
        return "Нет фото"
    thumbnail.short_description = 'Превью'