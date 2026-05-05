from django.contrib import admin
from .models import BookCopy, InventoryAudit


@admin.register(BookCopy)
class BookCopyAdmin(admin.ModelAdmin):
    list_display = ('book', 'branch', 'barcode', 'shelf_location', 'condition', 'status')
    list_filter = ('status', 'condition', 'branch')
    search_fields = ('book__title', 'barcode', 'shelf_location')
    readonly_fields = ('barcode', 'created_at')


@admin.register(InventoryAudit)
class InventoryAuditAdmin(admin.ModelAdmin):
    list_display = ('book_copy', 'action', 'performed_by', 'created_at')
    list_filter = ('action',)
    readonly_fields = ('book_copy', 'action', 'performed_by', 'old_value', 'new_value', 'created_at')
