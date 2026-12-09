from django.contrib import admin
from .models import Scholarship


@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = ("title", "country", "organism", "amount", "limit_date")
    search_fields = ("title", "organism", "country__name")
    list_filter = ("country", "limit_date")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "limit_date"