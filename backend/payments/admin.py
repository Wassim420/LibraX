from django.contrib import admin
from .models import Payment, Invoice


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('reference', 'user', 'payment_type', 'amount', 'status', 'created_at')
    list_filter = ('status', 'payment_type')
    search_fields = ('reference', 'user__username', 'user__email')
    date_hierarchy = 'created_at'


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'payment', 'issued_at')
    search_fields = ('invoice_number',)
