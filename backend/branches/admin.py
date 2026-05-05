from django.contrib import admin
from .models import Branch, InterBranchTransfer


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'city', 'is_active', 'total_books', 'available_books')
    list_filter = ('is_active', 'city')
    search_fields = ('name', 'code', 'city')
    filter_horizontal = ('staff',)


@admin.register(InterBranchTransfer)
class InterBranchTransferAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'status', 'requested_by', 'requested_at')
    list_filter = ('status',)
