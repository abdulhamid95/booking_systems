from django.urls import path

from .views import StaffListCreateView, StaffServiceView, WorkingHoursView

urlpatterns = [
    path("", StaffListCreateView.as_view(), name="staff-list-create"),
    path("<int:pk>/services", StaffServiceView.as_view(), name="staff-service-link"),
    path("<int:pk>/services/<int:service_id>", StaffServiceView.as_view(), name="staff-service-unlink"),
    path("<int:pk>/working-hours", WorkingHoursView.as_view(), name="staff-working-hours"),
]
