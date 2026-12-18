from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ('Internship Information', {
            'fields': ('student_id', 'faculty'),
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Internship Information', {
            'fields': ('student_id', 'faculty'),
        }),
    )
