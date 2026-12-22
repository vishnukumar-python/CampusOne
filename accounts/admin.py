from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        (
            'CampusOne Information',
            {
                'fields': (
                    'role',
                    'course',
                    'semester',
                    'subject',
                )
            }
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            'CampusOne Information',
            {
                'fields': (
                    'role',
                    'course',
                    'semester',
                    'subject',
                )
            }
        ),
    )

    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'role',
        'course',
        'semester',
        'subject',
        'is_staff',
    )

    list_filter = (
        'role',
        'course',
        'semester',
        'subject',
        'is_staff',
        'is_active',
    )


    