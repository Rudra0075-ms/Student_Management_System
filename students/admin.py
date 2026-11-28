from django.contrib import admin

from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "age", "created_by")
    list_filter = ("created_by",)
    search_fields = ("name", "email")
    ordering = ("name",)
