from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "user", "course", "phone", "age")
    list_filter = ("user", "course")
    search_fields = ("name", "user__username", "course", "phone")
    ordering = ("-id",)