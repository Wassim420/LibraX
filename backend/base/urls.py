from django.urls import path

from base.views import HomeView, dashboard_view, manage_loans_view ,books_list_view, members_list_view, logout_view


urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    
    path('dashboard/', dashboard_view, name='dashboard_home'),
    
    path('dashboard/books/', books_list_view, name='books_list'),
    
    path('dashboard/loans/', manage_loans_view, name='loans_manage'),

    path('dashboard/members/', members_list_view, name='members_list'),

    path('logout/', logout_view, name='logout'),
]