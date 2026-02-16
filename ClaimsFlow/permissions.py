from rest_framework import permissions


class IsSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'superadmin'


class IsOrgAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in ['superadmin', 'orgadmin']


class IsPracticeUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


class DataIsolationPermission(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'superadmin':
            return True
        
        if hasattr(obj, 'organization'):
            return obj.organization_id == request.user.organization_id
        
        return False


class IsOrganizationOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'superadmin':
            return True
        
        if hasattr(obj, 'organization'):
            return obj.organization_id == request.user.organization_id and request.user.role == 'orgadmin'
        
        return False


class CanViewOrganizationData(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'superadmin':
            return True
        
        if hasattr(obj, 'organization_id'):
            return obj.organization_id == request.user.organization_id
        
        if hasattr(obj, 'organization'):
            return obj.organization.id == request.user.organization_id
        
        return False
