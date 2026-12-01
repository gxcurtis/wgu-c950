#!/usr/bin/env python3
# Student ID: 011576592
# Student Name: Gino Curtis

from datetime import datetime

from package import Package, PackageStatus
from package_hash_table import PackageHashTable
from distance_table import DistanceTable
from delivery_scheduler import DeliveryScheduler
from clock import Clock


def print_package(
    package: Package,
    query_time: datetime
):
    """Display historical package information."""

    status = package.get_status_at(query_time)

    address = package.address
    zip_code = package.zip_code
    delivery_time = "-"
    notes = package.notes or ""

    clock = Clock()

    # Display the original address before its correction.
    correction_time = clock.parse_time("10:20 AM")

    if (
        package.id == 9
        and correction_time is not None
        and query_time < correction_time
    ):
        address = "300 State St"
        zip_code = "84103"

    # Derive delayed package availability from its notes.
    if "Delayed" in notes:
        available_time = clock.parse_time(notes)

        if (
            available_time is not None
            and query_time < available_time
        ):
            notes = "Delayed - not yet at hub"

    # Display delivery time only after delivery occurred.
    if (
        status == PackageStatus.DELIVERED
        and package.delivery_time is not None
    ):
        delivery_time = package.delivery_time.strftime(
            "%I:%M:%S %p"
        )

    print(
        f"{package.id:<4}"
        f"{package.truck_id:<7}"
        f"{address:<45}"
        f"{package.city:<20}"
        f"{zip_code:<8}"
        f"{package.weight:<8}"
        f"{package.deadline:<12}"
        f"{status.value:<15}"
        f"{delivery_time:<15}"
        f"{notes}"
    )


def print_header():
    print(
        f"{'ID':<4}"
        f"{'Truck':<7}"
        f"{'Address':<45}"
        f"{'City':<20}"
        f"{'ZIP':<8}"
        f"{'Weight':<8}"
        f"{'Deadline':<12}"
        f"{'Status':<15}"
        f"{'Delivered':<15}"
        f"{'Notes'}"
    )

    print("-" * 150)


def get_query_time() -> datetime:
    clock = Clock()

    while True:
        query_time = clock.parse_time(
            input("Enter time (HH:MM AM/PM): ")
        )

        if query_time is not None:
            return query_time

        print("Invalid time. Please try again.")


def menu(
    package_table: PackageHashTable,
    scheduler: DeliveryScheduler
):
    """Provide an interface for historical delivery queries."""

    while True:
        print("\nWGUPS Delivery System")
        print("=====================")
        print("1. View individual package")
        print("2. View all packages at a time")
        print("3. View delivery summary")
        print("4. Exit")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            try:
                package_id = int(
                    input("Enter package ID: ")
                )
            except ValueError:
                print("Invalid package ID.")
                continue

            package = package_table.get_package(
                package_id
            )

            if package is None:
                print("Package not found.")
                continue

            query_time = get_query_time()

            print(
                f"\nStatus at {query_time:%I:%M %p}"
            )

            print_header()
            print_package(package, query_time)

        elif choice == "2":
            query_time = get_query_time()

            print(
                f"\nStatus at {query_time:%I:%M %p}"
            )

            for truck in scheduler.trucks:
                print(f"\nTruck {truck.id}")

                packages = [
                    package
                    for package in package_table
                    if package.truck_id == truck.id
                ]

                if not packages:
                    print("Unused")
                    continue

                print_header()

                for package in packages:
                    print_package(package, query_time)

        elif choice == "3":
            scheduler.print_summary()

        elif choice == "4":
            break

        else:
            print("Invalid option.")


def main():
    # Load delivery locations and distances.
    distance_table = DistanceTable()

    # Populate the package hash table.
    package_table = PackageHashTable(distance_table)

    # Initialize and execute the delivery scheduler.
    scheduler = DeliveryScheduler(
        package_table,
        distance_table
    )

    scheduler.run()

    # Display final delivery results.
    scheduler.print_summary()

    # Allow historical queries without rerunning deliveries.
    menu(package_table, scheduler)


if __name__ == "__main__":
    main()
