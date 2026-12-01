import csv
from pathlib import Path
from location import Location

class DistanceTable:
    def __init__(self, csv_file="wgups_distance_table.csv"):
            # List to hold Location instances
            self.locations = []
            # Load data from provided distance table csv file
            self.load_from_csv(csv_file)

    # Parse location string into Location instance
    def set_locations(self, locations_list: list):
        for location in locations_list:
            location_data = location.split("\n")

            location_name = location_data[0].strip()

            location_address = (
                location_data[1].strip().strip(",")
            )

            # Normalize abbreviated addresses in the
            # supplied distance table.
            location_address = location_address.replace(
                "Central Sta ",
                "Central Station "
            )

            self.locations.append(
                Location(location_name, location_address)
            )

    # Get location by name
    def get_location(self, name: str) -> Location | None:
        for location in self.locations:
            if location.name.lower() == name.lower():
                return location        
        return None

    # Get location by address
    def get_location_by_address(self, address: str) -> Location | None:
        for location in self.locations:
            if location.address.lower() in address.lower():
                return location
        return None

    # Helper function for parsing distance table csv data
    def load_from_csv(self, csv_file):
        csv_file = Path(csv_file)
        if not csv_file.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_file}")
        
        with open(csv_file, "r", encoding="utf-8") as file:
            csv_data = list(csv.reader(file))
  
        locations_table_head = csv_data[7][2:] # Row 7, Column 3+
        self.set_locations(locations_table_head)

        # Parse data beginning at row 8
        rows = csv_data[8:]
        # Get distance data from row/column, or inversely, column/row
        for i, row in enumerate(rows):
            self.locations[i].set_zip_code(row[:2])
            for j, col in enumerate(row[2:]):
                try:
                    distance = float(col)
                except ValueError:
                    inverse_row = rows[j][2:]
                    distance = float(inverse_row[i])
                # Don't add self as location 
                if distance == 0.0:
                    continue
                self.locations[i].add_neighbor(self.locations[j], distance)
            # Sort neighbor references by distance (closest to furthest)
            self.locations[i].sort_neighbors()

    def print_locations(self):
        for location in self.locations:
            print(location)

        print(f"Total Locations: {len(self.locations)}")

if __name__ == "__main__":
    dt = DistanceTable()
    dt.print_locations()

        
    