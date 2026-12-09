from django.contrib import admin
from .models import Country, City, Installation, University, Photo



@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "currency")
    search_fields = ("name", "code", "currency")



@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "country")
    search_fields = ("name", "country__name")
    list_filter = ("country",)



@admin.register(Installation)
class InstallationAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)

class PhotoInline(admin.TabularInline):
    model = Photo
    extra = 1

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ("name", "acronym", "city", "city__country", "univ_type", "is_active", )
    search_fields = ("name", "city__name", "city__country__name",)
    list_filter = ("city__country", "univ_type", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("installations",)
    inlines = [PhotoInline]



