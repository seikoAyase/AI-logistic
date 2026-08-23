from backend.shipments.services import ShipmentService

def get_shipment_status(tracking_number: str, customer_id: int, db):
    shipment_service = ShipmentService(db)

    shipment = shipment_service.get_shipment_by_tracking_number(
        tracking_number=tracking_number,
        customer_id=customer_id,
    )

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
        "estimated_delivery_at": shipment.estimated_delivery_at
    }