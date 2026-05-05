from django.contrib import admin
from .models import Rental, RentalReturn, RentalRenewal, RentalConfig


class RentalReturnInline(admin.StackedInline):
    model = RentalReturn
    extra = 0


class RentalRenewalInline(admin.TabularInline):
    model = RentalRenewal
    extra = 0
    readonly_fields = ('previous_due_date', 'new_due_date', 'renewed_by', 'renewed_at')


@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    inlines = [RentalReturnInline, RentalRenewalInline]
    list_display = ('pk', 'member', 'book_copy', 'status', 'rental_date', 'due_date', 'fine_amount')
    list_filter = ('status',)
    search_fields = ('member__username', 'member__email', 'book_copy__book__title')
    date_hierarchy = 'rental_date'


@admin.register(RentalConfig)
class RentalConfigAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'default_duration_days', 'max_renewals', 'fine_per_day')
