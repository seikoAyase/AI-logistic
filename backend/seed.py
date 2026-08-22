# backend/seed.py

import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from backend.db.base import SessionLocal

from backend.users.models import User
from backend.users.enums import UserRole

from backend.warehouses.models import (
    Warehouse,
    WarehouseEmployee,
)
from backend.warehouses.enums import WarehousePosition

from backend.shipments.models import (
    Shipment,
    ShipmentItem,
)
from backend.shipments.enums import ShipmentStatus

from backend.tracking.models import TrackingEvent
from backend.tracking.enums import TrackingEventType

from backend.issues.models import ShipmentIssue
from backend.issues.enums import (
    ShipmentIssueType,
    ShipmentIssueStatus,
    ShipmentIssueSeverity,
)


pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def generate_tracking_number() -> str:
    return f"LOGI-{uuid4().hex[:12].upper()}"


def seed_users(db: Session) -> dict[str, User]:
    users = {
        "customer1": User(
            email="customer1@test.com",
            hashed_password=hash_password("password123"),
            full_name="Alex Johnson",
            role=UserRole.CUSTOMER,
            is_active=True,
        ),

        "customer2": User(
            email="customer2@test.com",
            hashed_password=hash_password("password123"),
            full_name="John Smith",
            role=UserRole.CUSTOMER,
            is_active=True,
        ),

        "manager1": User(
            email="manager.astana@test.com",
            hashed_password=hash_password("password123"),
            full_name="Astana Warehouse Manager",
            role=UserRole.WAREHOUSE_MANAGER,
            is_active=True,
        ),

        "manager2": User(
            email="manager.almaty@test.com",
            hashed_password=hash_password("password123"),
            full_name="Almaty Warehouse Manager",
            role=UserRole.WAREHOUSE_MANAGER,
            is_active=True,
        ),

        "admin": User(
            email="admin@test.com",
            hashed_password=hash_password("password123"),
            full_name="System Administrator",
            role=UserRole.ADMIN,
            is_active=True,
        ),
    }

    db.add_all(users.values())

    # Получаем id до commit
    db.flush()

    return users


def seed_warehouses(
    db: Session,
    users: dict[str, User],
) -> dict[str, Warehouse]:

    warehouses = {
        "astana": Warehouse(
            name="Astana Distribution Center",
            code="AST-01",
            country="Kazakhstan",
            city="Astana",
            address="Industrial Zone 15",
            is_active=True,
        ),

        "almaty": Warehouse(
            name="Almaty Logistics Hub",
            code="ALA-01",
            country="Kazakhstan",
            city="Almaty",
            address="Ryskulov Avenue 220",
            is_active=True,
        ),

        "shanghai": Warehouse(
            name="Shanghai International Warehouse",
            code="SHA-01",
            country="China",
            city="Shanghai",
            address="Pudong Logistics Zone 18",
            is_active=True,
        ),
    }

    db.add_all(warehouses.values())
    db.flush()

    employees = [
        WarehouseEmployee(
            user_id=users["manager1"].id,
            warehouse_id=warehouses["astana"].id,
            position=WarehousePosition.MANAGER,
            is_active=True,
        ),

        WarehouseEmployee(
            user_id=users["manager2"].id,
            warehouse_id=warehouses["almaty"].id,
            position=WarehousePosition.MANAGER,
            is_active=True,
        ),
    ]

    db.add_all(employees)
    db.flush()

    return warehouses


def create_shipment(
    db: Session,
    customer: User,
    items_data: list[dict],
    origin_country: str,
    origin_city: str,
    origin_address: str,
    destination_country: str,
    destination_city: str,
    destination_address: str,
    status: ShipmentStatus,
) -> Shipment:

    total_weight = Decimal("0")
    total_value = Decimal("0")

    for item in items_data:
        total_weight += (
            Decimal(str(item["weight"]))
            * item["quantity"]
        )

        total_value += (
            Decimal(str(item["declared_value"]))
            * item["quantity"]
        )

    shipment = Shipment(
        tracking_number=generate_tracking_number(),

        customer_id=customer.id,
        status=status,

        origin_country=origin_country,
        origin_city=origin_city,
        origin_address=origin_address,

        destination_country=destination_country,
        destination_city=destination_city,
        destination_address=destination_address,

        total_weight=total_weight,
        declared_value=total_value,

        estimated_delivery_at=(
            datetime.now(timezone.utc)
            + timedelta(days=random.randint(3, 10))
        ),
    )

    if status == ShipmentStatus.DELIVERED:
        shipment.delivered_at = (
            datetime.now(timezone.utc)
            - timedelta(days=1)
        )

    db.add(shipment)
    db.flush()

    for item_data in items_data:
        item = ShipmentItem(
            shipment_id=shipment.id,

            name=item_data["name"],
            description=item_data.get("description"),

            quantity=item_data["quantity"],

            weight=Decimal(
                str(item_data["weight"])
            ),

            declared_value=Decimal(
                str(item_data["declared_value"])
            ),
        )

        db.add(item)

    db.flush()

    return shipment


def seed_shipments(
    db: Session,
    users: dict[str, User],
) -> list[Shipment]:

    shipments = []

    shipments.append(
        create_shipment(
            db=db,
            customer=users["customer1"],

            origin_country="China",
            origin_city="Shanghai",
            origin_address="Pudong Logistics Zone",

            destination_country="Kazakhstan",
            destination_city="Astana",
            destination_address="Abay Avenue 25",

            status=ShipmentStatus.IN_TRANSIT,

            items_data=[
                {
                    "name": "Lenovo ThinkPad X1 Carbon",
                    "description": "Business laptop",
                    "quantity": 2,
                    "weight": 1.2,
                    "declared_value": 450000,
                },
                {
                    "name": "Logitech MX Master",
                    "description": "Wireless mouse",
                    "quantity": 2,
                    "weight": 0.15,
                    "declared_value": 55000,
                },
            ],
        )
    )

    shipments.append(
        create_shipment(
            db=db,
            customer=users["customer1"],

            origin_country="Kazakhstan",
            origin_city="Almaty",
            origin_address="Ryskulov Avenue 220",

            destination_country="Kazakhstan",
            destination_city="Astana",
            destination_address="Mangilik El 40",

            status=ShipmentStatus.DELIVERED,

            items_data=[
                {
                    "name": "Mechanical Keyboard",
                    "description": "RGB mechanical keyboard",
                    "quantity": 1,
                    "weight": 0.9,
                    "declared_value": 45000,
                },
            ],
        )
    )

    shipments.append(
        create_shipment(
            db=db,
            customer=users["customer2"],

            origin_country="China",
            origin_city="Shanghai",
            origin_address="Shanghai Export Center",

            destination_country="Kazakhstan",
            destination_city="Almaty",
            destination_address="Abai Avenue 120",

            status=ShipmentStatus.CUSTOMS_CLEARANCE,

            items_data=[
                {
                    "name": "Gaming Monitor",
                    "description": "27 inch 165Hz monitor",
                    "quantity": 1,
                    "weight": 6.5,
                    "declared_value": 180000,
                },
                {
                    "name": "USB-C Cable",
                    "description": "2 meter cable",
                    "quantity": 5,
                    "weight": 0.1,
                    "declared_value": 5000,
                },
            ],
        )
    )

    shipments.append(
        create_shipment(
            db=db,
            customer=users["customer2"],

            origin_country="Kazakhstan",
            origin_city="Astana",
            origin_address="Astana Distribution Center",

            destination_country="Kazakhstan",
            destination_city="Karaganda",
            destination_address="Bukhar Zhyrau 50",

            status=ShipmentStatus.CREATED,

            items_data=[
                {
                    "name": "Smartphone",
                    "description": "Android smartphone",
                    "quantity": 3,
                    "weight": 0.2,
                    "declared_value": 220000,
                },
            ],
        )
    )

    return shipments


def add_tracking_event(
    db: Session,
    shipment: Shipment,
    creator: User,
    event_type: TrackingEventType,
    warehouse: Warehouse | None,
    location: str,
    description: str,
    created_at: datetime,
) -> TrackingEvent:

    event = TrackingEvent(
        shipment_id=shipment.id,

        warehouse_id=(
            warehouse.id
            if warehouse is not None
            else None
        ),

        created_by=creator.id,

        event_type=event_type,

        location=location,
        description=description,

        created_at=created_at,
    )

    db.add(event)

    return event


def seed_tracking(
    db: Session,
    shipments: list[Shipment],
    users: dict[str, User],
    warehouses: dict[str, Warehouse],
):

    now = datetime.now(timezone.utc)

    # Shipment 1 — China -> Astana
    shipment = shipments[0]

    add_tracking_event(
        db,
        shipment,
        users["manager1"],
        TrackingEventType.ACCEPTED,
        warehouses["shanghai"],
        "Shanghai, China",
        "Shipment accepted at Shanghai warehouse",
        now - timedelta(days=4),
    )

    add_tracking_event(
        db,
        shipment,
        users["manager1"],
        TrackingEventType.DEPARTED,
        warehouses["shanghai"],
        "Shanghai, China",
        "Shipment departed from Shanghai warehouse",
        now - timedelta(days=3),
    )

    add_tracking_event(
        db,
        shipment,
        users["manager2"],
        TrackingEventType.ARRIVED,
        warehouses["almaty"],
        "Almaty, Kazakhstan",
        "Shipment arrived at Almaty logistics hub",
        now - timedelta(days=1),
    )

    # Shipment 2 — delivered
    shipment = shipments[1]

    add_tracking_event(
        db,
        shipment,
        users["manager2"],
        TrackingEventType.ACCEPTED,
        warehouses["almaty"],
        "Almaty",
        "Shipment accepted",
        now - timedelta(days=5),
    )

    add_tracking_event(
        db,
        shipment,
        users["manager2"],
        TrackingEventType.DEPARTED,
        warehouses["almaty"],
        "Almaty",
        "Shipment departed from Almaty",
        now - timedelta(days=4),
    )

    add_tracking_event(
        db,
        shipment,
        users["manager1"],
        TrackingEventType.ARRIVED,
        warehouses["astana"],
        "Astana",
        "Shipment arrived in Astana",
        now - timedelta(days=2),
    )

    add_tracking_event(
        db,
        shipment,
        users["manager1"],
        TrackingEventType.OUT_FOR_DELIVERY,
        warehouses["astana"],
        "Astana",
        "Shipment handed to courier",
        now - timedelta(days=1, hours=5),
    )

    add_tracking_event(
        db,
        shipment,
        users["manager1"],
        TrackingEventType.DELIVERED,
        warehouses["astana"],
        "Astana",
        "Shipment successfully delivered",
        now - timedelta(days=1),
    )

    # Shipment 3 — customs
    shipment = shipments[2]

    add_tracking_event(
        db,
        shipment,
        users["manager1"],
        TrackingEventType.ACCEPTED,
        warehouses["shanghai"],
        "Shanghai",
        "Shipment accepted in Shanghai",
        now - timedelta(days=6),
    )

    add_tracking_event(
        db,
        shipment,
        users["manager1"],
        TrackingEventType.DEPARTED,
        warehouses["shanghai"],
        "Shanghai",
        "Shipment departed China",
        now - timedelta(days=5),
    )

    add_tracking_event(
        db,
        shipment,
        users["manager2"],
        TrackingEventType.CUSTOMS_CLEARANCE,
        warehouses["almaty"],
        "Almaty Customs",
        "Shipment is currently undergoing customs clearance",
        now - timedelta(hours=12),
    )

    db.flush()


def seed_issues(
    db: Session,
    shipments: list[Shipment],
    users: dict[str, User],
):

    customs_issue = ShipmentIssue(
        shipment_id=shipments[2].id,

        reported_by=users["manager2"].id,

        issue_type=ShipmentIssueType.CUSTOMS_DELAY,

        status=ShipmentIssueStatus.OPEN,

        severity=ShipmentIssueSeverity.HIGH,

        description=(
            "Shipment has been delayed during customs "
            "clearance due to additional documentation."
        ),
    )

    db.add(customs_issue)

    db.flush()


def seed_database():
    db = SessionLocal()

    try:
        # Чтобы случайно не создать одинаковые seed данные
        existing_user = (
            db.query(User)
            .filter(User.email == "admin@test.com")
            .first()
        )

        if existing_user:
            print("Database already appears to be seeded.")
            print("Seed cancelled.")
            return

        print("Creating users...")
        users = seed_users(db)

        print("Creating warehouses...")
        warehouses = seed_warehouses(
            db,
            users,
        )

        print("Creating shipments...")
        shipments = seed_shipments(
            db,
            users,
        )

        print("Creating tracking events...")
        seed_tracking(
            db,
            shipments,
            users,
            warehouses,
        )

        print("Creating shipment issues...")
        seed_issues(
            db,
            shipments,
            users,
        )

        db.commit()

        print()
        print("Seed completed successfully.")
        print()
        print("Test accounts:")
        print("--------------------------------")
        print("customer1@test.com / password123")
        print("customer2@test.com / password123")
        print("manager.astana@test.com / password123")
        print("manager.almaty@test.com / password123")
        print("admin@test.com / password123")
        print("--------------------------------")

        print()
        print("Generated shipments:")

        for shipment in shipments:
            print(
                f"{shipment.tracking_number} "
                f"| {shipment.status.value}"
            )

    except Exception as exc:
        db.rollback()

        print("Seed failed:")
        print(exc)

        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()