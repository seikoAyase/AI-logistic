from enum import Enum

class ShipmentStatus(str, Enum):
    CREATED="created"
    CONFIRMED = "confirmed"
    ACCEPTED = "accepted"
    IN_TRANSIT = "in_transit"
    AT_WAREHOUSE = "at_warehouse"
    CUSTOMS_CLEARANCE = "customs_clearance"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    ON_HOLD = "on_hold"