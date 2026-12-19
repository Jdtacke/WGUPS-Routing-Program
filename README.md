# WGUPS Routing Program

A Python program that simulates package deliveries for the Western Governors University Parcel Service (WGUPS). 
It assigns packages to three trucks, plans routes with a nearest neighbor approach, and tracks delivery status, delivery times, and mileage.

## Features

- Stores packages in a custom hash table for lookup by package ID.
- Loads package and distance information from CSV files.
- Simulates deliveries at a truck speed of 18 mph.
- Accounts for delayed package loading and Package #9's address correction at 10:20 AM.
- Reports each truck's start time, finish time, and mileage, along with total mileage.
- Lets you check one package or all packages at a selected time.

## Requirements

- Python 3
- `packages.csv` and `distances.csv` in the project directory

The program uses Python's standard library and does not require third-party packages.

## Run

From the project directory, run:

`python main.py`

## Use

At startup, the program simulates the delivery routes and prints the trucks' schedules and mileage. Then choose an option from the menu:

1. Look up a package by ID at a specified time.
2. View all package statuses at a specified time.
3. Exit.

Enter times in `HH:MM` format, using a 24-hour clock (for example, `13:30`).

## Project files

The project is organized around these components:

- `main.py` — loads the data, runs the truck routes, and provides the command-line menu.
- `package.py` — defines the package data model.
- `hashtable.py` — stores and retrieves packages by ID using separate chaining.
- `packages.csv` — package records used by the simulation.
- `distances.csv` — address distance data used for route calculations.