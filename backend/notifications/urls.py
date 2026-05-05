from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.notification_list_view, name='list'),
    path('read/<int:pk>/', views.mark_read_view, name='mark_read'),
    path('read-all/', views.mark_all_read_view, name='mark_all_read'),
    path('preferences/', views.notification_preferences_view, name='preferences'),
    path('api/', views.notifications_api, name='api'),
]
