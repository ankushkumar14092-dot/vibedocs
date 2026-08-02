"""Domain entities."""

from aiguard_domain.entities.permission import Permission
from aiguard_domain.entities.role import Role
from aiguard_domain.entities.tenant import Tenant
from aiguard_domain.entities.user import User

__all__ = ["Tenant", "User", "Role", "Permission"]
