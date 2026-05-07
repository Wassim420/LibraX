from django.urls import path
from . import views

app_name = 'digital'

urlpatterns = [
    # Frontend views
    path('browse/', views.browse_view, name='browse'),
    path('books/<str:source>/<str:book_id>/', views.book_detail_view, name='detail'),
    path('books/gutenberg/<str:book_id>/read/', views.read_gutenberg_view, name='read_gutenberg'),
    path('shelf/', views.my_shelf_view, name='my_shelf'),
    
    # API endpoints
    path('api/books/default/', views.default_shelf_api, name='api_default'),
    path('api/books/search/', views.search_api, name='api_search'),
    path('api/bookmarks/toggle/', views.toggle_bookmark_api, name='api_bookmark_toggle'),
]
