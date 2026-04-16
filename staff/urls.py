from django.urls import path

from .views import StaffDetailView, StaffListCreateView, StaffServiceView, WorkingHoursView

urlpatterns = [
    path("", StaffListCreateView.as_view(), name="staff-list-create"),
    path("<int:pk>", StaffDetailView.as_view(), name="staff-detail"),
    path("<int:pk>/services", StaffServiceView.as_view(http_method_names=["post", "options"]), name="staff-service-link"),
    path("<int:pk>/services/<int:service_id>", StaffServiceView.as_view(http_method_names=["delete", "options"]), name="staff-service-unlink"),
    path("<int:pk>/working-hours", WorkingHoursView.as_view(http_method_names=["put", "options"]), name="staff-working-hours"),
    path("<int:pk>/working-hours/<int:day_of_week>", WorkingHoursView.as_view(http_method_names=["delete", "options"]), name="staff-working-hours-delete"),
]
