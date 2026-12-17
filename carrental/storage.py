"""Storage module: reads and writes the CSV and JSON files."""
import csv
import json
import os

from carrental.car import Car
from carrental.rental import Rental
from carrental.user import User

# The data folder always sits next to main.py, wherever the program starts.
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_DIR, "data")


class FileHandler:
    """Loads and saves the CSV data files and the JSON files."""

    HEADERS = {
        "cars.csv": ["car_id", "brand", "model", "price_per_day",
                     "in_service"],
        "rentals.csv": ["rental_id", "car_id", "car_name", "username",
                        "customer_name", "days", "daily_rate", "total",
                        "start_date", "rented_by"],
        "users.csv": ["username", "full_name", "role", "salt",
                      "password_hash"],
    }

    def __init__(self, folder=DATA_DIR):
        """Remember the data folder and create it if needed."""
        self.folder = folder
        os.makedirs(folder, exist_ok=True)

    def path(self, filename):
        """Return the full path of a file in the data folder."""
        return os.path.join(self.folder, filename)

    def exists(self, filename):
        """Return True if the file already exists."""
        return os.path.exists(self.path(filename))

    def read_objects(self, filename, factory):
        """Read a CSV file; skip the header, empty and damaged rows."""
        objects = []
        try:
            with open(self.path(filename), newline="",
                      encoding="utf-8-sig") as file:
                for number, row in enumerate(csv.reader(file)):
                    if number == 0 or not any(row):
                        continue
                    try:
                        objects.append(factory(row))
                    except (ValueError, IndexError):
                        print(f"Warning: {filename} row {number + 1} "
                              "skipped (damaged).")
        except FileNotFoundError:
            pass  # first run: nothing saved yet
        return objects

    def write_objects(self, filename, objects):
        """Write the header and one row per object."""
        path = self.path(filename)
        with open(path + ".tmp", "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(self.HEADERS[filename])
            writer.writerows(obj.to_row() for obj in objects)
        os.replace(path + ".tmp", path)

    def read_json(self, filename, default):
        """Read a JSON file; give the default if missing or damaged."""
        try:
            with open(self.path(filename), encoding="utf-8") as file:
                return json.load(file)
        except FileNotFoundError:
            return default
        except (json.JSONDecodeError, OSError):
            print(f"Warning: {filename} is damaged, using defaults.")
            return default

    def write_json(self, filename, data):
        """Write data to a JSON file safely; return the file path."""
        path = self.path(filename)
        with open(path + ".tmp", "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
        os.replace(path + ".tmp", path)
        return path

    def load_cars(self):
        """Return the cars from cars.csv."""
        return self.read_objects("cars.csv", Car.from_row)

    def save_cars(self, cars):
        """Save the cars to cars.csv."""
        self.write_objects("cars.csv", cars)

    def load_rentals(self):
        """Return the rentals from rentals.csv."""
        return self.read_objects("rentals.csv", Rental.from_row)

    def save_rentals(self, rentals):
        """Save the rentals to rentals.csv."""
        self.write_objects("rentals.csv", rentals)

    def load_users(self):
        """Return the accounts from users.csv."""
        return self.read_objects("users.csv", User.from_row)

    def save_users(self, users):
        """Save the accounts to users.csv."""
        self.write_objects("users.csv", users)
