from decimal import Decimal
from typing import Any
from langchain_core.tools import tool

from backend.shipments.services import ShipmentService
from backend.issues.enums import ShipmentIssueSeverity, ShipmentIssueType
from backend.issues.services import ShipmentIssueService
from backend.issues.schemas import ShipmentIssueCreate
from backend.users.models import User


def create_shipment_tools(
    shipment_service: ShipmentService,
    issue_service: ShipmentIssueService,
    current_user: User,
) -> list[Any]:
    """
    Tool Factory.
    Isolates auth user context (current_user).
    """

    @tool
    async def get_my_shipments() -> list[dict]:
        """
        Get all shipments of current auth user.
        Returns tracking numbers, statuses, routes, and total weights.
        """
        shipments = await shipment_service.get_customer_shipments(customer_id=current_user.id)
        return [
            {
                "tracking_number": shipment.tracking_number,
                "status": shipment.status.value if hasattr(shipment.status, "value") else str(shipment.status),
                "origin": f"{shipment.origin_city}, {shipment.origin_country}",
                "destination": f"{shipment.destination_city}, {shipment.destination_country}",
                "total_weight_kg": float(shipment.total_weight),
            }
            for shipment in shipments
        ]

    @tool
    async def get_shipment_tracking_history(tracking_number: str) -> dict:
        """
        Get the detailed movement history and current status of a specific shipment by its tracking number.
        Use this tool when the user asks where the shipment is currently located or where it has been previously.
        Args:
            tracking_number: The unique tracking number of the shipment (e.g., 'LOGI-123456').
        """
        try:
            shipment = await shipment_service.get_shipment_by_tracking_number(
                tracking_number=tracking_number,
                customer_id=current_user.id,
            )
        except Exception:
            return {"error": f"Shipment with tracking number {tracking_number} not found or belongs to another user."}

        history = []
        for event in getattr(shipment, "tracking_events", []):
            history.append({
                "timestamp": event.created_at.strftime("%Y-%m-%d %H:%M"),
                "event_type": event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type),
                "location": event.location or "not defined",
                "description": event.description or "",
            })

        return {
            "tracking_number": shipment.tracking_number,
            "current_status": shipment.status.value if hasattr(shipment.status, "value") else str(shipment.status),
            "estimated_delivery": shipment.estimated_delivery_at.isoformat() if shipment.estimated_delivery_at else "not defined",
            "history": history,
        }

    @tool
    async def report_issue(
        tracking_number: str,
        issue_type: str,
        description: str,
        severity: str = "medium",
    ) -> dict:
        """
        Register a complaint or incident for a shipment (delay, damage, loss, etc.).
        Use this tool when the user reports a problem with their shipment.

        Args:
            tracking_number: The tracking number of the shipment.
            issue_type: The type of issue. Allowed values: 'damaged', 'customs_delay', 'address_problem', 'lost', 'delivery_delay', 'other'.
            description: A detailed description of the issue provided by the user.
            severity: The severity level: 'low', 'medium', 'high', 'critical'. Defaults to 'medium'.
        """
        try:
            shipment = await shipment_service.get_shipment_by_tracking_number(
                tracking_number=tracking_number,
                customer_id=current_user.id,
            )
        except Exception:
            return {"error": f"Shipment with tracking number {tracking_number} not found or belongs to another user."}

        try:
            validated_issue_type = ShipmentIssueType(issue_type.lower())
        except ValueError:
            validated_issue_type = ShipmentIssueType.OTHER

        try:
            validated_issue_severity = ShipmentIssueSeverity(severity.lower())
        except ValueError:
            validated_issue_severity = ShipmentIssueSeverity.MEDIUM

        issue_data = ShipmentIssueCreate(
            shipment_id=shipment.id,
            issue_type=validated_issue_type,
            severity=validated_issue_severity,
            description=description,
        )

        created_issue = await issue_service.create(
            shipment_id=shipment.id,
            current_user=current_user,
            data=issue_data,
        )

        return {
            "status": "success",
            "issue_id": created_issue.id,
            "message": f"Issue #{created_issue.id} registered successfully. Support has already been notified.",
        }

    return [
        get_my_shipments,
        get_shipment_tracking_history,
        report_issue,
    ]