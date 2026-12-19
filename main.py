# Joshua Tackett Student ID# 012419436

"""
WGUPS Routing Program

This program simulates the delivery of packages using three trucks and two drivers.

PROGRAM FLOW:
1. Load package data into a hash table for fast O(1) lookups.
2. Load distance data and map each address to an index.
3. Assign packages to trucks manually.
4. Deliver packages using a nearest neighbor algorithm.
5. Track delivery times and total mileage for each truck.
6. Provide a user interface to check package status at any time.

KEY DESIGN DECISIONS:
- A hash table is used for efficient package lookup by ID.
- A nearest neighbor algorithm is used to approximate an optimal delivery route.
- Truck speed is assumed constant at 18 mph.
- Package #9 has a delayed address correction at 10:20 AM.
"""

from hashtable import HashTable
from package import Package
from datetime import datetime, timedelta


# -------------------- LOAD PACKAGES --------------------

def load_packages(filename, hash_table):
    """
        Reads package data from a CSV file and inserts each package into the hash table.

        PROCESS:
        - Each row in the CSV represents a package.
        - A Package object is created and initialized with status "At Hub".
        - The package is inserted into the hash table for quick retrieval.

        WHY:
        - Using a hash table allows constant-time lookup when retrieving packages later.
        """

    with open(filename, "r") as file:
        next(file)

        for line in file:
            line = line.strip()
            if not line:
                continue

            parts = line.split(",")

            package_id = int(parts[0])
            address = parts[1]
            city = parts[2]
            zip_code = parts[4]
            deadline = parts[5]
            weight = parts[6]
            note = parts[7] if len(parts) > 7 else None

            package = Package(
                package_id, address, city, zip_code,
                deadline, weight, "At Hub", note=note
            )

            hash_table.insert(package)


# -------------------- DISTANCE LOADING --------------------

def load_distance_data(filename):
    """
        Loads distance data and builds an address lookup dictionary.

        RETURNS:
        - distances: 2D list (distance matrix)
        - address_dict: maps address -> index in matrix

        HOW IT WORKS:
        - Each row represents distances from one address to others.
        - The matrix is symmetric, meaning distance A->B = B->A.
        - Only half the matrix is filled, so we must handle that later.

        WHY:
        - Using indices instead of strings improves lookup efficiency.
        """
    distances = []
    address_dict = {}
    index = 0

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue

            parts = line.split(",")

            address = parts.pop(0)
            address_dict[address] = index

            row = []
            for value in parts:
                row.append(float(value) if value != "" else 0.0)

            distances.append(row)
            index += 1

    return distances, address_dict


# -------------------- DISTANCE LOOKUP --------------------

def get_distance(address1, address2, distances, address_dict):
    """
        Returns the distance between two addresses.

        HOW:
        - Convert addresses to indices using address_dict.
        - Because only half the matrix is stored, check which index is larger.
        - Access the correct value from the matrix.

        WHY:
        - This avoids duplicating distance data and saves memory.
        """
    index1 = address_dict[address1]
    index2 = address_dict[address2]

    if index1 >= index2:
        return distances[index1][index2]
    else:
        return distances[index2][index1]


# -------------------- DELIVERY ALGORITHM --------------------

def deliver_packages(package_ids, hash_table, distances, address_dict, start_time, truck_id):
    """
        Simulates delivering packages using a nearest neighbor algorithm.

        PROCESS:
        1. Load all packages onto the truck at the start time.
        2. While packages remain:
            - Find the closest package to the current location.
            - Travel to that location.
            - Mark the package as delivered.
        3. Track total distance traveled and delivery times.

        WHY NEAREST NEIGHBOR:
        - This greedy algorithm selects the closest next stop.
        - It is simple and provides a reasonable approximation of an optimal route.

        RETURNS:
        - Final time when truck finishes deliveries
        - Total distance traveled by the truck
        """
    current_time = start_time
    current_location = "4001 South 700 East"  # Hub (Starting location address)
    remaining_packages = package_ids.copy()
    total_distance = 0

    # Load packages onto truck
    for pkg_id in remaining_packages:
        pkg = hash_table.lookup(pkg_id)

        if pkg.note and "Delayed" in pkg.note:
            delay_time = datetime.strptime("09:05", "%H:%M")
            pkg.loading_time = max(start_time, delay_time)
        else:
            pkg.loading_time = start_time

        pkg.truck_id = truck_id
        pkg.status = "En Route"

    # Deliver packages
    while remaining_packages:

        # Fix package 9 address at 10:20 AM
        address_fix_time = datetime.strptime("10:20", "%H:%M")
        package9 = hash_table.lookup(9)

        if current_time >= address_fix_time and package9.address != "410 S State St":
            package9.address = "410 S State St"
            package9.city = "Salt Lake City"
            package9.zip_code = "84111"

        closest_package_id = None
        min_distance = float('inf')

        for pkg_id in remaining_packages:
            pkg = hash_table.lookup(pkg_id)

            # Skip package 9 until address is corrected
            if pkg.package_id == 9 and current_time < address_fix_time:
                continue

            # Find nearest package
            if pkg.loading_time and current_time < pkg.loading_time:
                continue

            distance = get_distance(current_location, pkg.address, distances, address_dict)

            if distance < min_distance:
                min_distance = distance
                closest_package_id = pkg_id

        # Safety check (should not happen, but prevents crash)
        if closest_package_id is None:
            current_time += timedelta(minutes=1)
            continue

        # Update mileage
        total_distance += min_distance

        # Deliver package
        pkg = hash_table.lookup(closest_package_id)
        travel_time = timedelta(hours=min_distance / 18)
        current_time += travel_time

        pkg.delivery_time = current_time
        pkg.status = "Delivered"

        # Move truck to new location
        current_location = pkg.address
        remaining_packages.remove(closest_package_id)

    return current_time, total_distance


# -------------------- PACKAGE STATUS --------------------

def get_package_status(pkg, query_time):
    """
        Determines the status of a package at a specific time.

        RETURNS:
        - "At Hub" if not yet loaded
        - "En Route" if on truck but not delivered
        - "Delivered" if delivery time has passed
        """
    if pkg.delivery_time and query_time >= pkg.delivery_time:
        return "Delivered"
    elif pkg.loading_time and query_time >= pkg.loading_time:
        return "En Route"
    else:
        return "At Hub"


# -------------------- PACKAGE #9 ADDRESS FIX --------------------

def get_package_display_address(pkg, query_time):
    address_fix_time = datetime.strptime("10:20", "%H:%M")
    """
         Handles incorrect address for Package #9.
        - Package #9 uses its original (incorrect) address until query_time exceeds address_fix_time (10:20 AM)
        - Before 10:20 AM → show original (incorrect) address
        - At/after 10:20 AM → show corrected address

        WHY:
        - Requirement states address correction is not known until 10:20 AM.
    """
    if pkg.package_id == 9:
        if query_time < address_fix_time:
            return "300 State St"  # always show original before fix
        else:
            return "410 S State St., Salt Lake City, UT 84111"

    return pkg.address


# -------------------- MAIN PROGRAM --------------------

if __name__ == "__main__":

    # Initialize hash table and load package data
    my_hash_table = HashTable()
    load_packages("packages.csv", my_hash_table)

    # Load distance data from distances.csv
    distances, address_dict = load_distance_data("distances.csv")

    # Truck package assignments
    truck1_packages = [1, 13, 14, 15, 16, 19, 20, 29, 30, 31, 34, 37, 40]
    truck2_packages = [3, 6, 18, 25, 28, 32, 36, 38, 33, 35, 39]
    truck3_packages = [2, 4, 5, 7, 8, 9, 10, 11, 12, 17, 21, 22, 23, 24, 26, 27]

    # Truck start times
    truck1_start = datetime.strptime("08:00", "%H:%M")
    truck2_start = datetime.strptime("09:05", "%H:%M")

    # Deliver packages for trucks 1 and 2
    truck1_end, truck1_miles = deliver_packages(truck1_packages, my_hash_table, distances, address_dict, truck1_start,
                                                1)
    truck2_end, truck2_miles = deliver_packages(truck2_packages, my_hash_table, distances, address_dict, truck2_start,
                                                2)

    # Truck 3 starts after truck completes delivery route
    address_fix_time = datetime.strptime("10:20", "%H:%M")
    truck3_start = max(min(truck1_end, truck2_end), address_fix_time)
    # truck3_start = max(truck1_end, truck2_end, address_fix_time)

    truck3_end, truck3_miles = deliver_packages(truck3_packages, my_hash_table, distances, address_dict, truck3_start,
                                                3)

    # -------------------- OUTPUT OF ALL TRUCKS START/END TIMES AND TOTAL MILEAGE --------------------
    print()
    print("Truck 1 Start:", truck1_start.strftime("%H:%M"))
    print("Truck 1 End:", truck1_end.strftime("%H:%M"))
    print("Truck 1 Mileage:", round(truck1_miles, 2), "miles")

    print()
    print("Truck 2 Start:", truck2_start.strftime("%H:%M"))
    print("Truck 2 End:", truck2_end.strftime("%H:%M"))
    print("Truck 2 Mileage:", round(truck2_miles, 2), "miles")

    print()
    print("Truck 3 Start:", truck3_start.strftime("%H:%M"))
    print("Truck 3 End:", truck3_end.strftime("%H:%M"))
    print("Truck 3 Mileage:", round(truck3_miles, 2), "miles")

    total_mileage = truck1_miles + truck2_miles + truck3_miles

    print()
    print("Total mileage for all trucks:", round(total_mileage, 2), "miles")

    # -------------------- USER INTERFACE --------------------

    while True:
        print("\n1. Lookup Package by ID and Time")
        print("2. View All Packages and Time")
        print("3. Exit")

        choice = input("Enter choice: ")

        # If user choices Option 1, they can look up status of individual packages
        if choice == "1":
            pkg_id = int(input("Enter Package ID: "))
            time_str = input("Enter time (HH:MM): ")
            query_time = datetime.strptime(time_str, "%H:%M")

            pkg = my_hash_table.lookup(pkg_id)

            if pkg:
                display_address = get_package_display_address(pkg, query_time)
                status = get_package_status(pkg, query_time)

                if status == "Delivered":
                    status_str = f"Delivered at {pkg.delivery_time.strftime('%H:%M %p')}"
                elif status == "En Route":
                    status_str = f"En Route (Loaded at {pkg.loading_time.strftime('%H:%M %p')})"
                else:
                    status_str = "At Hub"

                print(f"Package: {pkg.package_id} | "
                      f"Address: {display_address} | "
                      f"Deadline: {pkg.deadline} | "
                      f"City: {pkg.city} | "
                      f"Zip Code: {pkg.zip_code} | "
                      f"Weight: {pkg.weight} Kilograms | "
                      f"Status: {status_str} | "
                      f"Truck: {pkg.truck_id} | "
                      f"Note: {pkg.note if pkg.note else 'None'}")

            else:
                print(f"No package found with ID {pkg_id}")

        # If user choices Option 2, they can look up status of all packages
        elif choice == "2":
            time_str = input("Enter time (HH:MM): ")
            query_time = datetime.strptime(time_str, "%H:%M")

            for pkg_id in range(1, 41):
                pkg = my_hash_table.lookup(pkg_id)

                if pkg:
                    display_address = get_package_display_address(pkg, query_time)
                    status = get_package_status(pkg, query_time)

                    if status == "Delivered":
                        status_str = f"Delivered at {pkg.delivery_time.strftime('%H:%M %p')}"
                    elif status == "En Route":
                        status_str = f"En Route (Loaded at {pkg.loading_time.strftime('%H:%M %p')}"
                    else:
                        status_str = "At Hub"

                    print(f"Package: {pkg.package_id} | "
                          f"Address: {display_address} | "
                          f"Deadline: {pkg.deadline} | "
                          f"City: {pkg.city} | "
                          f"Zip Code: {pkg.zip_code} | "
                          f"Weight: {pkg.weight} Kilograms | "
                          f"Status: {status_str} | "
                          f"Truck: {pkg.truck_id} | "
                          f"Note: {pkg.note if pkg.note else 'None'}")

        # Option 3 is to exit program
        elif choice == "3":
            break