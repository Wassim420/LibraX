from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    path('', views.inventory_list_view, name='list'),
    path('dashboard/', views.inventory_dashboard_view, name='dashboard'),
    path('add/', views.copy_add_view, name='copy_add'),
    path('<int:pk>/', views.copy_detail_view, name='copy_detail'),
    path('<int:pk>/edit/', views.copy_edit_view, name='copy_edit'),
]
