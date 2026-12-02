from truck import Truck
from location import Location


class RoutePlanner:
    # Find the nearest delivery location.
    def get_next_location(self, truck: Truck) -> Location:
        destinations = {
            package.location
            for package in truck.packages
        }

        if truck.location in destinations:
            return truck.location

        for neighbor in truck.location.neighbors:
            if neighbor.location in destinations:
                return neighbor.location  # pyright: ignore[reportReturnType]

        raise ValueError("No valid delivery destination found")

    # Deliver packages at the current location.
    def deliver_at_location(self, truck: Truck):
        for package in truck.packages.copy():
            if package.location is truck.location:
                truck.deliver_package(package)

    # Execute delivery route and return to hub.
    def execute_route(self, truck: Truck):
        truck.depart()

        while truck.packages:
            destination = self.get_next_location(truck)

            truck.travel_to(destination)

            self.deliver_at_location(truck)

        truck.return_to_hub()