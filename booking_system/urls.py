from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from bookings.urls import admin_urlpatterns, public_business_urlpatterns, public_urlpatterns

urlpatterns = [
    path("admin/", admin.site.urls),

    # ── API Docs ───────────────────────────────────────────────
    path("api/schema", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),

    # ── Auth ──────────────────────────────────────────────────
    path("api/auth/login", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/refresh", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/", include("users.urls")),

    # ── Business Admin ────────────────────────────────────────
    path("api/services/", include("services.urls")),
    path("api/staff/", include("staff.urls")),
    path("api/bookings/", include((admin_urlpatterns, "bookings-admin"))),

    # ── Public ────────────────────────────────────────────────
    path("api/public/<int:business_id>/", include((public_business_urlpatterns, "public-business"))),
    path("api/public/", include((public_urlpatterns, "public"))),
]
