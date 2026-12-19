class Package:
    # Represents a package to be delivered by the delivery system
    def __init__(self, package_id, address, city, zip_code, deadline, weight, status,
                 loading_time=None, delivery_time=None, truck_id=None, note=None):
        self.package_id = package_id
        self.address = address
        self.city = city
        self.zip_code = zip_code
        self.deadline = deadline
        self.weight = weight
        self.status = status
        self.loading_time = loading_time
        self.delivery_time = delivery_time
        self.truck_id = truck_id
        self.note = note

    def __str__(self):
        """ Returns a formatted string representation of the package,
        including delivery and loading times, truck assignment, and notes.
        """
        delivered = self.delivery_time.strftime("%H:%M") if self.delivery_time else "N/A"
        loaded = self.loading_time.strftime("%H:%M") if self.loading_time else "N/A"
        note_str = f" | Note: {self.note}" if self.note else ""

        return (f"Package {self.package_id} | {self.address}, {self.city}, {self.zip_code} | "
                f"Deadline: {self.deadline} | Status: {self.status} | "
                f"Truck: {self.truck_id} | Loaded: {loaded} | Delivered: {delivered}{note_str}")