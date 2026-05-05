# loans/urls.py
from django.urls import path
# Import your view from the loans app's views.py file
from .views import manage_loans_view 

urlpatterns = [
    path('', manage_loans_view, name='loans_manage'),
]