from enum import Enum


class ShipmentIssueType(str, Enum):
    DAMAGED = "damaged"
    CUSTOMS_DELAY = "customs_delay"
    ADDRESS_PROBLEM = "address_problem"
    LOST = "lost"
    PAYMENT_PROBLEM = "payment_problem"
    DELIVERY_DELAY = "delivery_delay"
    OTHER = "other"


class ShipmentIssueStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CANCELLED = "cancelled"


class ShipmentIssueSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"