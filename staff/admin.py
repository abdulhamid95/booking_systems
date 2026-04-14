from django.contrib import admin

from .models import Staff, StaffService, WorkingHours

admin.site.register(Staff)
admin.site.register(WorkingHours)
admin.site.register(StaffService)
