from enum import Enum

class UserRole(str, Enum):
    CUSTOMER = "customer"
    WAREHOUSE_MANAGER = "warehouse_manager"
    ADMIN = "admin"
