import re
from datetime import datetime, timedelta

from truck import Truck
from package import Package, PackageStatus
from package_hash_table import PackageHashTable
from distance_table import DistanceTable
from route_planner import RoutePlanner


class DeliveryScheduler:
    def __init__(
        self,
        package_hash_table: PackageHashTable,
        distance_table: DistanceTable
    ):
        self.package_hash_table = package_hash_table
        self.distance_table = distance_table
        self.route_planner = RoutePlanner()

        self.hub = distance_table.locations[0]

        self.truck1 = Truck(1, self.hub)
        self.truck2 = Truck(2, self.hub)
        self.truck3 = Truck(3, self.hub)

        self.trucks = [
            self.truck1,
            self.truck2,
            self.truck3
        ]

        self.address_corrected = False

    def is_package_eligible(
        self,
        package: Package,
        truck: Truck,
        departure_time: datetime
    ) -> bool:
        """Determine whether a package can be loaded."""

        if package.status == PackageStatus.DELIVERED:
            return False

        if package.location is None:
            raise ValueError(
                f"Package {package.id} has no location"
            )

        notes = package.notes or ""

        # Enforce truck-specific restrictions.
        match = re.search(
            r"Can only be on truck (\d+)",
            notes,
            re.IGNORECASE
        )

        if match and int(match.group(1)) != truck.id:
            return False

        # Enforce delayed package availability.
        if "Delayed" in notes:
            available_time = truck.clock.parse_time(notes)

            if (
                available_time is None
                or departure_time < available_time
            ):
                return False

        # Exclude packages with incorrect addresses.
        if (
            "Wrong address listed" in notes
            and not self.address_corrected
        ):
            return False

        return True

    def get_proximity(
        self,
        package: Package,
        selected: list[Package]
    ) -> float:
        """Find the closest distance to the selected load."""

        locations = [p.location for p in selected]

        if not locations:
            locations = [self.hub]

        distances = []

        for location in locations:
            if location is None:
                continue

            if location is package.location:
                return 0.0

            for neighbor in location.neighbors:
                if neighbor.location is package.location:
                    distances.append(neighbor.distance)
                    break

        return min(distances, default=float("inf"))

    def is_route_feasible(
        self,
        truck: Truck,
        packages: list[Package],
        departure_time: datetime
    ) -> bool:
        """Predict whether a proposed route meets deadlines.

        Simulate nearest-neighbor routing without modifying
        the actual trucks or packages.
        """

        if len(packages) > truck.capacity:
            return False

        remaining = packages.copy()
        location = self.hub
        current_time = departure_time

        while remaining:
            destinations = {
                package.location
                for package in remaining
            }

            if location not in destinations:
                neighbor = next(
                    (
                        neighbor
                        for neighbor in location.neighbors
                        if neighbor.location in destinations
                    ),
                    None
                )

                if neighbor is None:
                    return False

                current_time += timedelta(
                    hours=neighbor.distance / truck.speed
                )

                location = neighbor.location

            # Simulate deliveries at the current location.
            for package in remaining.copy():
                if package.location is not location:
                    continue

                deadline = truck.clock.parse_time(
                    package.deadline
                )

                if (
                    deadline is not None
                    and current_time > deadline
                ):
                    return False

                remaining.remove(package)

        return True

    def select_packages(
        self,
        truck: Truck,
        departure_time: datetime
    ) -> list[int]:
        """Construct a constraint-aware delivery load."""

        candidates = [
            package
            for package in self.package_hash_table
            if self.is_package_eligible(
                package,
                truck,
                departure_time
            )
        ]

        selected: list[Package] = []

        # Keep grouped packages together.
        grouped = [
            package
            for package in self.package_hash_table
            if (
                package.id
                in self.package_hash_table.grouped_package_ids
                and package.status != PackageStatus.DELIVERED
            )
        ]

        if grouped and all(p in candidates for p in grouped):
            selected.extend(grouped)

        # Prevent individual selection of grouped packages.
        candidates = [
            package
            for package in candidates
            if package not in grouped
        ]

        # Prioritize truck-restricted and delayed packages.
        required = [
            package
            for package in candidates
            if (
                "Can only be on truck" in (package.notes or "")
                or "Delayed" in (package.notes or "")
            )
        ]

        selected.extend(required)

        candidates = [
            package
            for package in candidates
            if package not in selected
        ]

        if not self.is_route_feasible(
            truck,
            selected,
            departure_time
        ):
            raise ValueError(
                f"Truck {truck.id}: mandatory load infeasible"
            )

        # Prioritize packages with the earliest deadlines.
        candidates.sort(
            key=lambda package: (
                truck.clock.parse_time(package.deadline)
                or datetime.max,
                package.id
            )
        )

        for package in candidates.copy():
            if len(selected) >= truck.capacity:
                break

            if package.deadline == "EOD":
                continue

            proposed = selected + [package]

            if self.is_route_feasible(
                truck,
                proposed,
                departure_time
            ):
                selected.append(package)
                candidates.remove(package)

        # Fill remaining capacity using geographic proximity.
        # Only accept additions that preserve existing deadlines.
        while candidates and len(selected) < truck.capacity:
            package = min(
                candidates,
                key=lambda p: (
                    self.get_proximity(p, selected),
                    p.id
                )
            )

            candidates.remove(package)

            proposed = selected + [package]

            if self.is_route_feasible(
                truck,
                proposed,
                departure_time
            ):
                selected.append(package)

        return [package.id for package in selected]

    def load_truck(
        self,
        truck: Truck,
        package_ids: list[int]
    ):
        """Load eligible packages onto the truck."""

        for package_id in package_ids:
            package = self.package_hash_table.get_package(
                package_id
            )

            if package is None:
                raise ValueError(
                    f"Package {package_id} not found"
                )

            if not self.is_package_eligible(
                package,
                truck,
                truck.clock.time
            ):
                raise ValueError(
                    f"Package {package_id} is unavailable"
                )

            package.status = PackageStatus.AT_HUB
            truck.load_package(package)

    def correct_package_address(self):
        """Apply the address correction provided at 10:20 AM."""

        package = self.package_hash_table.get_package(9)

        if package is None:
            raise ValueError("Package 9 not found")

        address = "410 S State St"

        location = self.distance_table.get_location_by_address(
            address
        )

        if location is None:
            raise ValueError("Corrected location not found")

        if (
            package.location is not None
            and package in package.location.packages
        ):
            package.location.packages.remove(package)

        package.address = address
        package.zip_code = "84111"
        package.set_location(location)

        location.packages.append(package)

        self.address_corrected = True

    def dispatch_truck(
        self,
        truck: Truck,
        departure_time: datetime
    ):
        """Select, load and deliver packages."""

        if truck.location is not self.hub:
            raise ValueError("Truck is not at the hub")

        if truck.packages:
            raise ValueError("Truck is not empty")

        if departure_time < truck.clock.time:
            raise ValueError("Truck is not available yet")

        truck.clock.time = departure_time

        package_ids = self.select_packages(
            truck,
            departure_time
        )

        if not package_ids:
            return

        print(
            f"Truck {truck.id} departing at "
            f"{departure_time:%I:%M %p}"
        )

        print(f"Packages: {package_ids}")

        self.load_truck(truck, package_ids)
        self.route_planner.execute_route(truck)

    def run(self):
        """Coordinate deliveries using two drivers."""

        # Driver 1 remains assigned to Truck 1.
        self.dispatch_truck(
            self.truck1,
            self.truck1.clock.time
        )

        # Driver 2 waits for delayed packages.
        departure_time = self.truck2.clock.parse_time(
            "9:05 AM"
        )
        assert departure_time is not None

        self.dispatch_truck(
            self.truck2,
            departure_time
        )

        # Truck 1 returns for another load after the
        # address correction becomes available.
        correction_time = self.truck1.clock.parse_time(
            "10:20 AM"
        )
        assert correction_time is not None

        departure_time = max(
            self.truck1.clock.time,
            correction_time
        )

        self.truck1.clock.time = departure_time
        self.correct_package_address()

        self.dispatch_truck(
            self.truck1,
            departure_time
        )

        self.validate_deliveries()

    def validate_deliveries(self):
        """Verify delivery completion, deadlines and mileage."""

        for package in self.package_hash_table:
            if (
                package.status != PackageStatus.DELIVERED
                or package.delivery_time is None
            ):
                raise ValueError(
                    f"Package {package.id} was not delivered"
                )

            deadline = self.truck1.clock.parse_time(
                package.deadline
            )

            if (
                deadline is not None
                and package.delivery_time > deadline
            ):
                raise ValueError(
                    f"Package {package.id} missed deadline"
                )

        if self.get_total_mileage() >= 140:
            raise ValueError("Mileage limit exceeded")

        print("\nAll packages delivered within deadlines.")
        print("Total mileage is within the required limit.")

    def get_total_mileage(self) -> float:
        return sum(
            truck.mileage
            for truck in self.trucks
        )

    def print_summary(self):
        for truck in self.trucks:
            if truck.mileage == 0:
                print(f"Truck {truck.id}: Unused")
                continue

            print(
                f"Truck {truck.id}: "
                f"{truck.mileage:.2f} miles, "
                f"returned at {truck.clock}"
            )

        print(
            f"Total mileage: "
            f"{self.get_total_mileage():.2f}"
        )
