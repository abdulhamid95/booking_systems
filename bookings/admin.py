from django.contrib import admin
from django.core.exceptions import ValidationError
from django.contrib import messages

from .models import Booking, Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "created_at")
    search_fields = ("name", "email")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("reference_code", "customer", "service", "staff", "status", "start_datetime", "end_datetime")
    list_filter = ("status", "business")
    search_fields = ("reference_code", "customer__email")
    readonly_fields = ("reference_code", "created_at")
    date_hierarchy = "start_datetime"
    ordering = ("-start_datetime",)

    def save_model(self, request, obj, form, change):
        try:
            obj.full_clean()
        except ValidationError as e:
            self.message_user(request, f"Booking conflict: {'; '.join(e.messages)}", level=messages.ERROR)
            return
        super().save_model(request, obj, form, change)