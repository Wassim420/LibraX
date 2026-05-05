from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('rentals/', views.rental_report_view, name='rental_report'),
    path('revenue/', views.revenue_report_view, name='revenue_report'),
    path('members/', views.member_report_view, name='member_report'),
    path('branches/', views.branch_report_view, name='branch_report'),
    path('api/charts/', views.chart_data_api, name='chart_data'),
]
