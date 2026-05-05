from django.urls import path
from . import views

app_name = 'rentals'

urlpatterns = [
    # Staff management
    path('', views.rental_list_view, name='list'),
    path('create/', views.rental_create_view, name='create'),
    path('<int:pk>/', views.rental_detail_view, name='detail'),
    path('<int:pk>/approve/', views.rental_approve_view, name='approve'),
    path('<int:pk>/return/', views.rental_return_view, name='return'),
    path('<int:pk>/renew/', views.rental_renew_view, name='renew'),

    # Member self-service
    path('my/', views.my_rentals_view, name='my_rentals'),
    path('request/<int:copy_id>/', views.rental_request_view, name='request'),
]
