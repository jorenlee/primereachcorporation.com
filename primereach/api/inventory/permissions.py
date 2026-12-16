from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.authtoken.models import Token
from .models import UserRole


def workspace_role(request):
    """Only the private Nuxt service token may assert a Google session's email."""
    if hasattr(request, '_workspace_role'):
        return request._workspace_role
    user = request.user
    role = None
    if user and user.is_authenticated:
        if user.is_superuser:
            role = UserRole.Role.SUPER_ADMIN
        elif user.username == 'inventory_reader' and isinstance(request.auth, Token):
            email = request.headers.get('X-Prime-User-Email', '').strip().lower()
            if email:
                role = UserRole.objects.filter(email__iexact=email).values_list('role', flat=True).first() or UserRole.Role.STAFF
        else:
            role = UserRole.objects.filter(email__iexact=user.email).values_list('role', flat=True).first() if user.email else None
            if role is None and user.is_staff:
                role = UserRole.Role.ADMIN
    request._workspace_role = role
    return role


class RolePermission(BasePermission):
    def has_permission(self, request, view):
        role = workspace_role(request)
        if not role:
            return False
        if request.method in SAFE_METHODS:
            return True
        if request.method == 'DELETE':
            return role == UserRole.Role.SUPER_ADMIN
        return role in (UserRole.Role.SUPER_ADMIN, UserRole.Role.ADMIN)


class InventoryPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        role = workspace_role(request)
        if role:
            return request.method in SAFE_METHODS or role in (UserRole.Role.SUPER_ADMIN, UserRole.Role.ADMIN)
        if request.method not in SAFE_METHODS or not hasattr(view, 'queryset'):
            return False
        model = view.queryset.model._meta
        return user.has_perm(f'{model.app_label}.view_{model.model_name}')
