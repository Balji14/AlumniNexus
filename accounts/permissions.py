"""
Role-based access control helpers.

Every view that should only be reachable by a specific role uses one of these
rather than relying on the UI to hide links — the gap that let any logged-in
user hit alumni-only/admin-only endpoints directly in the old Node backend.
"""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    """Decorator for function-based views. Usage: @role_required('alumni', 'admin')"""

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            if request.user.role not in roles:
                raise PermissionDenied("You do not have access to this page.")
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin for class-based views. Set `allowed_roles = ("alumni", "admin")`."""

    allowed_roles = ()
    raise_exception = True

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role in self.allowed_roles
