from django.urls import path
from . import views

app_name = 'reservations'

urlpatterns = [
    path('reserve/<int:book_id>/', views.reserve_book_view, name='reserve'),
    path('my/', views.my_reservations_view, name='my_reservations'),
    path('cancel/<int:pk>/', views.cancel_reservation_view, name='cancel'),
    path('admin/', views.reservation_admin_view, name='admin_list'),
    path('fulfill/<int:pk>/', views.fulfill_reservation_view, name='fulfill'),
]
