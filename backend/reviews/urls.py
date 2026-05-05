from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('add/<slug:book_slug>/', views.add_review_view, name='add'),
    path('edit/<int:pk>/', views.edit_review_view, name='edit'),
    path('delete/<int:pk>/', views.delete_review_view, name='delete'),
    path('my/', views.my_reviews_view, name='my_reviews'),
    path('moderation/', views.review_moderation_view, name='moderation'),
    path('toggle/<int:pk>/', views.toggle_review_approval, name='toggle_approval'),
]
