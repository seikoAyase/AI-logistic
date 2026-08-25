from backend.shipments.services import ShipmentService
from fastapi import HTTPException

def get_shipment_status(tracking_number: str, customer_id: int, db):
    shipment_service = ShipmentService(db)

    try:
        shipment = shipment_service.get_shipment_by_tracking_number(
            tracking_number=tracking_number,
            customer_id=customer_id,
        )
    except HTTPException:
        return {
            "success": False,
            "message": "shipment not found"
        }

    if shipment is None:
        return {
            "success": False,
            "message": "shipment not found"
        }

    return {
        "success": True,
        "tracking_number": shipment.tracking_number,
        "status": shipment.status,
        "origin_city": shipment.origin_city,
        "destination_city": shipment.destination_city,
        "estimated_delivery_at": shipment.estimated_delivery_at,
        "declared_value": shipment.declared_value,
        "total_weight": shipment.total_weight,
    }

# def get_my_shipments(customer_id, db) -> list[dict]:
#     service = ShipmentService(db)

#     shipments = service.get_customer_shipments(
#         customer_id=customer_id
#     )

#     if shipments is None:
#         return {
#             "success": False,
#             "message": "shipments not found"
#         }

#     return {
#         "success": True,

#     }