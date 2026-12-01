from datetime import datetime

from truck import Truck
from package import PackageStatus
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

    def load_truck(
        self,
        truck: Truck,
        package_ids: list[int]
    ):
        for package_id in package_ids:
            package = self.package_hash_table.get_package(
                package_id
            )

            if package is None:
                raise ValueError(
                    f"Package {package_id} not found"
                )

            if package.status == PackageStatus.DELAYED:
                available_time = truck.clock.parse_time(
                    "9:05 AM"
                )

                if (
                    available_time is None
                    or truck.clock.time < available_time
                ):
                    raise ValueError(
                        f"Package {package_id} unavailable"
                    )

                package.status = PackageStatus.AT_HUB

            truck.load_package(package)

    def correct_package_address(self):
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

    def dispatch_truck(
        self,
        truck: Truck,
        package_ids: list[int],
        departure_time: datetime
    ):
        truck.clock.time = departure_time

        self.load_truck(truck, package_ids)
        self.route_planner.execute_route(truck)

    def run(self):
        # Truck 1: Grouped and early-deadline packages.
        self.dispatch_truck(
            self.truck1,
            [4, 5, 7, 10, 13, 14, 15, 16,
             19, 20, 21, 29, 34, 37],
            self.truck1.clock.time
        )

        # Truck 2: Delayed and truck-specific packages.
        departure_time = self.truck2.clock.parse_time(
            "9:05 AM"
        )
        assert departure_time is not None

        self.dispatch_truck(
            self.truck2,
            [1, 3, 6, 11, 12, 18, 23, 25,
             27, 28, 30, 31, 32, 36, 38, 40],
            departure_time
        )

        # Truck 3: Remaining packages.
        # Driver 1 must be available, and package 9
        # cannot be corrected before 10:20 AM.
        correction_time = self.truck3.clock.parse_time(
            "10:20 AM"
        )
        assert correction_time is not None

        departure_time = max(
            self.truck1.clock.time,
            correction_time
        )

        self.truck3.clock.time = departure_time
        self.correct_package_address()

        self.dispatch_truck(
            self.truck3,
            [2, 8, 9, 17, 22, 24, 26, 33, 35, 39],
            departure_time
        )

    def get_total_mileage(self) -> float:
        return sum(
            truck.mileage
            for truck in self.trucks
        )

    def print_summary(self):
        for truck in self.trucks:
            print(
                f"Truck {truck.id}: "
                f"{truck.mileage:.2f} miles, "
                f"returned at {truck.clock}"
            )

        print(
            f"Total mileage: "
            f"{self.get_total_mileage():.2f}"
        )
