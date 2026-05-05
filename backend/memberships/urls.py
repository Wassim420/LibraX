from django.urls import path
from . import views

app_name = 'memberships'

urlpatterns = [
    path('plans/', views.plans_view, name='plans'),
    path('subscribe/<int:plan_id>/', views.subscribe_view, name='subscribe'),
    path('my/', views.my_membership_view, name='my_membership'),
    path('cancel/', views.cancel_membership_view, name='cancel'),
    path('admin/', views.membership_admin_view, name='admin_list'),
]
