from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('my/', views.my_payments_view, name='my_payments'),
    path('pay/<int:payment_id>/', views.pay_fine_view, name='pay_fine'),
    path('admin/', views.payment_admin_view, name='admin_list'),
    path('fine/<int:rental_id>/', views.create_fine_payment, name='create_fine'),
]
