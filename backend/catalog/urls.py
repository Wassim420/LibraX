from django.urls import path
from . import views

app_name = 'catalog'

urlpatterns = [
    # Public
    path('', views.catalog_browse_view, name='browse'),
    path('search/', views.book_search_api, name='search_api'),
    path('authors/', views.author_list_view, name='author_list'),
    path('authors/<slug:slug>/', views.author_detail_view, name='author_detail'),
    path('genres/', views.genre_list_view, name='genre_list'),
    path('book/<slug:slug>/', views.book_detail_view, name='book_detail'),

    # Staff management
    path('manage/book/add/', views.book_create_view, name='book_create'),
    path('manage/book/<slug:slug>/edit/', views.book_edit_view, name='book_edit'),
    path('manage/book/<slug:slug>/delete/', views.book_delete_view, name='book_delete'),
    path('manage/author/add/', views.author_create_view, name='author_create'),
    path('manage/genre/add/', views.genre_create_view, name='genre_create'),
]
