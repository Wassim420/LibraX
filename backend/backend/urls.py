from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),


    # Public pages
    path('', include('public.urls')),

    # Auth & accounts
    path('accounts/', include('accounts.urls')),

    # Dashboard (reports)
    path('dashboard/', include('reports.urls')),

    # Catalog
    path('catalog/', include('catalog.urls')),

    # Branches
    path('branches/', include('branches.urls')),

    # Inventory
    path('inventory/', include('inventory.urls')),

    # Rentals
    path('rentals/', include('rentals.urls')),

    # eLibrary
    path('elibrary/', include('elibrary.urls')),

    # Memberships
    path('memberships/', include('memberships.urls')),

    # Payments
    path('payments/', include('payments.urls')),

    # Reservations
    path('reservations/', include('reservations.urls')),

    # Notifications
    path('notifications/', include('notifications.urls')),

    # Reviews
    path('reviews/', include('reviews.urls')),

    # Digital Library
    path('digital/', include('digital.urls')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])