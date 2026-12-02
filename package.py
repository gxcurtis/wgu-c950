from __future__ import annotations
from typing import TYPE_CHECKING
from enum import Enum

class PackageStatus(Enum):
    AT_HUB = "at the hub"
    EN_ROUTE = "en route"
    DELAYED = "delayed"
    DELIVERED = "delivered"

if TYPE_CHECKING:
    from datetime import datetime
    from location import Location

class Package:
    def __init__(self, package_id, **package_data):
        self.id = int(package_id)
        self.address = package_data.get("delivery_address")
        self.city = package_data.get("delivery_city")
        self.weight = package_data.get("package_weight")
        self.state = package_data.get("delivery_state")
        self.zip_code = package_data.get("delivery_zip_code")
        self.deadline = package_data.get("delivery_deadline")
        self.notes = package_data.get("delivery_notes")
        self.status: PackageStatus | None = package_data.get("delivery_status")
        self.location: Location | None = None
        self.departure_time: datetime | None = None
        self.delivery_time: datetime | None = None
        self.truck_id: int | None = None

    def __str__(self):
        return f"{self.id:<5}{self.status.value.title():<15}{self.deadline:<15}{self.address + ', ' + self.city + ', ' + self.state + ' ' + self.zip_code:<70}{self.notes:<45}" # pyright: ignore[reportOptionalMemberAccess, reportOptionalOperand]

    def set_location(self, location: Location):
        self.location = location

    def get_status_at(self, query_time: datetime) -> PackageStatus:
        if (
            self.delivery_time is not None
            and query_time >= self.delivery_time
        ):
            return PackageStatus.DELIVERED

        if (
            self.departure_time is not None
            and query_time >= self.departure_time
        ):
            return PackageStatus.EN_ROUTE

        # Check delayed package availability.
        if self.notes and "Delayed" in self.notes:
            from clock import Clock

            available_time = Clock().parse_time(self.notes)

            if (
                available_time is not None
                and query_time < available_time
            ):
                return PackageStatus.DELAYED

        return PackageStatus.AT_HUB
