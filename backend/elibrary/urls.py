from django.urls import path
from . import views

app_name = 'elibrary'

urlpatterns = [
    path('', views.elibrary_home_view, name='home'),
    path('read/<int:book_id>/', views.reader_view, name='read'),
    path('download/<int:book_id>/', views.download_book_view, name='download'),
    path('history/', views.reading_history_view, name='history'),
    path('reading-list/toggle/<int:book_id>/', views.toggle_reading_list, name='toggle_reading_list'),

    # API endpoints
    path('api/progress/<int:session_id>/', views.update_progress_api, name='update_progress'),
    path('api/bookmark/<int:session_id>/', views.add_bookmark_api, name='add_bookmark'),
]
