from rest_framework.permissions import BasePermission

from .models import User


class IsBusinessAdmin(BasePermission):
    """
    Grants access only to authenticated users who:
    - Have role=admin
    - Are linked to a business (business is not None)

    Used for all business management endpoints.
    Data isolation (seeing only own business data) is enforced in each view
    via filter(business=request.user.business).
    """
    message = "Only business admins can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
            and request.user.business_id is not None
        )
