from django.contrib import admin

from .models import Staff, StaffService, WorkingHours


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ("user", "business", "is_active", "created_at")
    list_filter = ("is_active", "business")
    search_fields = ("user__email",)


@admin.register(WorkingHours)
class WorkingHoursAdmin(admin.ModelAdmin):
    list_display = ("staff", "day_of_week", "start_time", "end_time")
    list_filter = ("day_of_week", "staff__business")
    search_fields = ("staff__user__email",)


@admin.register(StaffService)
class StaffServiceAdmin(admin.ModelAdmin):
    list_display = ("staff", "service")
    list_filter = ("service__business",)
    search_fields = ("staff__user__email", "service__name")