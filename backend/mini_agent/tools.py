from langchain_core.tools import tool

from backend.shipments.services import ShipmentService


def create_shipment_tools(
    shipment_service: ShipmentService,
    current_user,
):
    @tool
    def get_my_shipments() -> list[dict]:
        """Get all user's shipments."""

        shipments = shipment_service.get_customer_shipments(
            customer_id=current_user.id
        )

        return [
            {
                "tracking_number": shipment.tracking_number,
                "status": shipment.status,
            }
            for shipment in shipments
        ]

    @tool
    def shipment_status(tracking_number: str) -> dict:
        """Get current status of user's shipment."""

        shipment = shipment_service.get_shipment_by_tracking_number(
            tracking_number=tracking_number,
            customer_id=current_user.id,
        )

        return {
            "tracking_number": shipment.tracking_number,
            "status": shipment.status,
        }

    return [
        get_my_shipments,
        shipment_status,
    ]