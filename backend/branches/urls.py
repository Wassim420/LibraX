from django.urls import path
from . import views

app_name = 'branches'

urlpatterns = [
    path('', views.branch_list_view, name='branch_list'),
    path('<int:pk>/', views.branch_detail_view, name='branch_detail'),
    path('create/', views.branch_create_view, name='branch_create'),
    path('<int:pk>/edit/', views.branch_edit_view, name='branch_edit'),
    path('transfers/', views.transfer_list_view, name='transfer_list'),
    path('transfers/request/', views.transfer_request_view, name='transfer_request'),
]
