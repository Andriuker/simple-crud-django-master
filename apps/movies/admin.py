from django.contrib import admin
from .models import Categories, Movies


# Register your models here.
@admin.register(Categories)
class CategoriesAdmin(admin.ModelAdmin):
    list_display = ('name', 'filtration_stage', 'minimum_age', 'technical_spec', 'updated')
    search_fields = ('name', 'filtration_stage', 'technical_spec')


@admin.register(Movies)
class DispensersAdmin(admin.ModelAdmin):
    list_display = ('serial_code', 'name', 'client_name', 'category', 'release_date', 'operational_status')
    list_filter = ('operational_status', 'category')
    search_fields = ('serial_code', 'name', 'client_name', 'location')
