#!/usr/bin/env python3
# Student ID: 011576592
# Student Name: Gino Curtis

from datetime import datetime

from package import Package, PackageStatus
from package_hash_table import PackageHashTable
from distance_table import DistanceTable
from delivery_scheduler import DeliveryScheduler
from clock import Clock


def print_package(package: Package, query_time: datetime):
    """Display package information at the requested time."""

    status = package.get_status_at(query_time)
    address = package.address
    zip_code = package.zip_code
    delivery_time = "-"
    notes = ""

    # Package 9's corrected address is unavailable before 10:20 AM.
    if package.id == 9 and query_time.hour * 60 + query_time.minute < 620:
        address = "300 State St"
        zip_code = "84103"

    # Identify packages that have not yet arrived at the hub.
    if package.id in (6, 25, 28, 32):
        if query_time.hour * 60 + query_time.minute < 545:
            notes = "Delayed - not yet at hub"

    # Only display delivery time after the package was delivered.
    if status == PackageStatus.DELIVERED:
        delivery_time = package.delivery_time.strftime("%I:%M %p")

    print(
        f"{package.id:<4}"
        f"{package.truck_id:<7}"
        f"{address:<43}"
        f"{package.city:<20}"
        f"{zip_code:<8}"
        f"{package.weight:<8}"
        f"{package.deadline:<12}"
        f"{status.value:<15}"
        f"{delivery_time:<12}"
        f"{notes}"
    )


def print_header():
    """Display package table column headings."""

    print(
        f"{'ID':<4}"
        f"{'Truck':<7}"
        f"{'Address':<43}"
        f"{'City':<20}"
        f"{'ZIP':<8}"
        f"{'Weight':<8}"
        f"{'Deadline':<12}"
        f"{'Status':<15}"
        f"{'Delivered':<12}"
        f"{'Notes'}"
    )

    print("-" * 150)


def get_query_time() -> datetime:
    """Prompt the user for a valid time."""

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
    """Provide an interface for querying delivery results."""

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
                package_id = int(input("Enter package ID: "))
            except ValueError:
                print("Invalid package ID.")
                continue

            package = package_table.get_package(package_id)

            if package is None:
                print("Package not found.")
                continue

            query_time = get_query_time()

            print(f"\nStatus at {query_time:%I:%M %p}")
            print_header()
            print_package(package, query_time)

        elif choice == "2":
            query_time = get_query_time()

            print(f"\nStatus at {query_time:%I:%M %p}")

            for truck in scheduler.trucks:
                print(f"\nTruck {truck.id}")
                print_header()

                for package in package_table:
                    if package.truck_id == truck.id:
                        print_package(package, query_time)

        elif choice == "3":
            scheduler.print_summary()

        elif choice == "4":
            break

        else:
            print("Invalid option.")


def main():
    # Initialize delivery locations and package data.
    distance_table = DistanceTable()
    package_table = PackageHashTable(distance_table)

    # Execute the delivery simulation.
    scheduler = DeliveryScheduler(
        package_table,
        distance_table
    )

    scheduler.run()

    # Display completed delivery results.
    scheduler.print_summary()

    # Allow the user to query historical package statuses.
    menu(package_table, scheduler)


if __name__ == "__main__":
    main()

