"""
APP/urls.py
"""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.settlement_main, name='settlement_main'),
    path('about/', views.about_settlement, name='about'),
    path('infrastructure/', views.infrastructure, name='infrastructure'),
    path('news/', views.news_list, name='news_list'),
    path('news/<int:news_id>/', views.news_detail, name='news_detail'),
    path('parcels/', views.parcel_list, name='parcel_list'),
    path('parcels/<int:parcel_id>/', views.parcel_detail, name='parcel_detail'),
    path('gallery/', views.gallery_list, name='gallery_list'),
    path('documents/', views.document_list, name='document_list'),
    path('contacts/', views.contacts, name='contacts'),
]