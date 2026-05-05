from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Profile, ActivityLog


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    inlines = [ProfileInline]
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'library_id', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'library_id')
    ordering = ('-date_joined',)

    fieldsets = UserAdmin.fieldsets + (
        ('LibraX Info', {
            'fields': ('role', 'phone', 'address', 'photo', 'date_of_birth', 'bio', 'library_id', 'email_verified')
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('LibraX Info', {
            'fields': ('email', 'first_name', 'last_name', 'role', 'phone')
        }),
    )


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'ip_address', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('user__username', 'user__email', 'description')
    readonly_fields = ('user', 'action', 'description', 'ip_address', 'metadata', 'created_at')
    date_hierarchy = 'created_at'
