from django.contrib import admin
from .models import Categories, Movies, WorkOrder


# Register your models here.
@admin.register(Categories)
class CategoriesAdmin(admin.ModelAdmin):
    list_display = ('name', 'filtration_stage', 'minimum_age', 'stock_quantity', 'min_stock_threshold', 'updated')
    search_fields = ('name', 'filtration_stage', 'technical_spec')


@admin.register(Movies)
class DispensersAdmin(admin.ModelAdmin):
    list_display = ('serial_code', 'name', 'client_name', 'category', 'release_date', 'operational_status')
    list_filter = ('operational_status', 'category')
    search_fields = ('serial_code', 'name', 'client_name', 'location')


@admin.register(WorkOrder)
class WorkOrderAdmin(admin.ModelAdmin):
    list_display = ('order_code', 'name', 'dispenser', 'visit_type', 'status', 'assigned_technician', 'scheduled_date')
    list_filter = ('status', 'visit_type', 'offline_captured')
    search_fields = ('order_code', 'name', 'assigned_technician', 'dispenser__serial_code')
