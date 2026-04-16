from django.urls import path

from .views import (
    BookingCancelView,
    BookingListView,
    PublicAvailableSlotsView,
    PublicCancelBookingView,
    PublicCreateBookingView,
    PublicServiceListView,
    PublicStaffListView,
)

# Admin booking endpoints
admin_urlpatterns = [
    path("", BookingListView.as_view(), name="booking-list"),
    path("<int:pk>/cancel", BookingCancelView.as_view(), name="booking-cancel"),
]

# Public booking endpoints (prefixed with /api/public/{business_id}/)
public_business_urlpatterns = [
    path("services", PublicServiceListView.as_view(), name="public-service-list"),
    path("staff", PublicStaffListView.as_view(), name="public-staff-list"),
    path("slots", PublicAvailableSlotsView.as_view(), name="public-slots"),
    path("bookings", PublicCreateBookingView.as_view(), name="public-booking-create"),
]

# Public booking management (no business_id needed)
public_urlpatterns = [
    path("bookings/<str:reference_code>/cancel", PublicCancelBookingView.as_view(), name="public-booking-cancel"),
]
