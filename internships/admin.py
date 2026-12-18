from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import InternshipRequest

@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'company_name',
        'position',
        'status'
    )

    list_filter = ('status',)

    search_fields = (
        'student__username',
        'company_name',
        'position',
    )
