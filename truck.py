from package import Package, PackageStatus
from location import Location
from clock import Clock


class Truck:
    def __init__(self, truck_id: int, hub: Location):
        self.id = truck_id
        self.capacity = 16
        self.speed = 18.0
        self.packages: list[Package] = []
        self.hub = hub
        self.location = hub
        self.mileage = 0.0
        self.clock = Clock()

    def load_package(self, package: Package):
        if package in self.packages:
            raise ValueError("Package already loaded")
        
        if len(self.packages) >= self.capacity:
            raise ValueError("Truck is at capacity")

        self.packages.append(package)
        package.truck_id = self.id

    def depart(self):
        for package in self.packages:
            package.status = PackageStatus.EN_ROUTE
            package.departure_time = self.clock.time

    def travel_to(self, destination: Location):
        if self.location is destination:
            return

        for neighbor in self.location.neighbors:
            if neighbor.location is destination:
                distance = neighbor.distance

                self.clock.update_time(
                    hours=distance / self.speed
                )

                self.mileage += distance
                self.location = destination
                return

        raise ValueError("Destination not found")

    def deliver_package(self, package: Package):
        if package not in self.packages:
            raise ValueError("Package not loaded")

        if package.location is not self.location:
            raise ValueError("Incorrect delivery location")

        package.status = PackageStatus.DELIVERED
        package.delivery_time = self.clock.time

        self.packages.remove(package)

    def return_to_hub(self):
        self.travel_to(self.hub)
