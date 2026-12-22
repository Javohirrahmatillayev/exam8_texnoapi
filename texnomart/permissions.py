from rest_framework.permissions import BasePermission


class IsOwnerOrAdmin(BasePermission):
    """Obyektni faqat egasi yoki admin o'zgartira oladi."""

    message = "Bu izoh sizniki emas."

    def has_object_permission(self, request, view, obj):
        return obj.user_id == request.user.id or request.user.is_staff
