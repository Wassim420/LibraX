from django.contrib import admin
from .models import MembershipPlan, Membership


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'tier', 'price_monthly', 'price_yearly', 'max_physical_rentals', 'max_digital_reads', 'is_active', 'is_popular')
    list_filter = ('tier', 'is_active')


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'start_date', 'end_date', 'is_active', 'auto_renew')
    list_filter = ('is_active', 'plan')
    search_fields = ('user__username', 'user__email')
