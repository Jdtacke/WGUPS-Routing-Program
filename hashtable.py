from package import Package

class HashTable:
    def __init__(self):
        # Initialize hash table with 10 buckets (lists) for separate chaining
        self.size = 10
        self.table = [[] for _ in range(self.size)]

    def hash_function(self, package_id):
        # Modulo-based hash function to determine bucket index
        return package_id % self.size

    def insert(self, package):
        # Insert a package into the hash table
        bucket_index = self.hash_function(package.package_id)
        bucket = self.table[bucket_index]

        # If package ID already exists, replace it
        for i, existing_package in enumerate(bucket):
            if existing_package.package_id == package.package_id:
                bucket[i] = package
                return

        # Otherwise, append package to the bucket
        bucket.append(package)

    def lookup(self, package_id):
        # Retrieve a package by its ID
        bucket_index = self.hash_function(package_id)
        bucket = self.table[bucket_index]

        for package in bucket:
            if package.package_id == package_id:
                return package

        # Return None if not found
        return None
