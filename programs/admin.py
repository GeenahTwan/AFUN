from django.contrib import admin
from .models import Domain, Program, Language, Formation


@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("name", "domain")
    search_fields = ("name",)
    list_filter = ("domain",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    list_display = (
        "university", "program", "level", "language", "annual_fee", "reference_year",
    )
    search_fields = ("university__name", "program__name")
    list_filter = ("level", "language")
    autocomplete_fields = ("university", "program")
