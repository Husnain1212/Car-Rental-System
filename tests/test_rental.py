import io
from contextlib import redirect_stdout
import json
import os
import tempfile
import unittest
from datetime import date, timedelta

from carrental.accounts import Accounts
from carrental.car import Car
from carrental.rental import Rental
from carrental.sales import SalesReport
from carrental.settings import Settings
from carrental.shop import RentalShop
from carrental.storage import FileHandler
from carrental.user import User


class TempFolderCase(unittest.TestCase):
    """Base class: every test gets its own temporary data folder."""

    def setUp(self):
        """Create the folder and the main objects."""
        self.tmp = tempfile.TemporaryDirectory()
        self.handler = FileHandler(self.tmp.name)
        self.settings = Settings(self.handler)
        self.shop = RentalShop(self.handler, self.settings)
        self.accounts = Accounts(self.handler)

    def tearDown(self):
        """Remove the temporary folder."""
        self.tmp.cleanup()


class UserTests(TempFolderCase):
    """Tests for User and Accounts."""

    def test_password_hash_and_login(self):
        """Passwords are hashed; right and wrong logins."""
        self.accounts.create_admin("boss", "Boss", "adminpw1")
        user = self.accounts.authenticate("BOSS", "adminpw1")
        self.assertTrue(user.is_admin())
        self.assertNotIn("adminpw1", user.to_row())
        with self.assertRaises(ValueError):
            self.accounts.authenticate("boss", "wrong")

    def test_rules(self):
        """Short passwords, bad names and duplicates are rejected."""
        with self.assertRaises(ValueError):
            User.create("ali", "Ali", "customer", "123")
        with self.assertRaises(ValueError):
            User.create("a b", "Ali", "customer", "secret1")
        self.accounts.register_customer("ali", "Ali", "secret1")
        with self.assertRaises(ValueError):
            self.accounts.register_customer("ali", "Other", "secret1")

    def test_accounts_are_saved(self):
        """Accounts survive a restart."""
        self.accounts.register_customer("ali", "Ali", "secret1")
        again = Accounts(FileHandler(self.tmp.name))
        self.assertTrue(again.authenticate("ali", "secret1"))


class CarTests(unittest.TestCase):
    """Tests for the Car class."""

    def test_price_and_discount(self):
        """The discount starts at the given number of days."""
        car = Car(1, "VW", "Golf", 40.0)
        self.assertEqual(car.calculate_cost(3, 7, 10), 120.0)
        self.assertEqual(car.calculate_cost(7, 7, 10), 252.0)
        self.assertEqual(car.calculate_cost(7, 7, 0), 280.0)

    def test_bad_price(self):
        """A price of 0 is rejected."""
        with self.assertRaises(ValueError):
            Car(1, "VW", "Golf", 0)
        with self.assertRaises(ValueError):
            Car(1, "VW", "Golf", 10).set_price(-5)


class SettingsTests(TempFolderCase):
    """Tests for the Settings class."""

    def test_defaults_and_save(self):
        """Changes are saved in settings.json and loaded again."""
        self.assertEqual(self.settings.get("currency"), "EUR")
        self.settings.update("business_name", "City Cars")
        self.settings.update("max_days", "14")
        again = Settings(FileHandler(self.tmp.name))
        self.assertEqual(again.get("business_name"), "City Cars")
        self.assertEqual(again.get("max_days"), 14)
        self.assertEqual(again.money(5), "5.00 EUR")

    def test_bad_values(self):
        """Bad values are rejected and nothing changes."""
        for key, value in (("max_days", "0"), ("max_days", "abc"),
                           ("max_days", "2.5"), ("discount_percent", "80"),
                           ("business_name", "  "), ("currency", "TOOLONG")):
            with self.assertRaises(ValueError):
                self.settings.update(key, value)
        self.assertEqual(self.settings.get("max_days"), 30)

def test_damaged_file_uses_defaults(self):
        """A broken settings.json does not crash the program."""
        with open(os.path.join(self.tmp.name, "settings.json"), "w") as f:
            f.write("{ not json")
        buf = io.StringIO()
        with redirect_stdout(buf):
            loaded = Settings(FileHandler(self.tmp.name))
        self.assertEqual(loaded.get("business_name"), "Daily Car Rental")

   


class ShopTests(TempFolderCase):
    """Tests for RentalShop."""

    def setUp(self):
        """Add an admin and a customer."""
        super().setUp()
        self.admin = self.accounts.create_admin("boss", "Boss", "adminpw1")
        self.ali = self.accounts.register_customer("ali", "Ali", "secret1")

    def test_rent_and_block_second_rental(self):
        """A rented car disappears from the free list."""
        rental = self.shop.rent_car(1, self.ali, 3)
        self.assertEqual(rental.total, 87.0)
        self.assertNotIn(1, [c.car_id for c in self.shop.available_cars()])
        with self.assertRaises(ValueError):
            self.shop.rent_car(1, self.ali, 1)

    def test_car_is_free_after_due_date(self):
        """A car comes back by itself when the rental time is over."""
        old = Rental(1, 1, "Toyota Yaris", "ali", "Ali", 2, 29.0, 58.0,
                     date.today() - timedelta(days=5))
        self.shop.rentals.append(old)
        self.assertIsNone(self.shop.current_rental(1))

    def test_only_customers_rent(self):
        """An admin account cannot be the renter."""
        with self.assertRaises(ValueError):
            self.shop.rent_car(1, self.admin, 2)

    def test_limits_come_from_settings(self):
        """Max days and the discount follow the setup."""
        self.settings.update("max_days", "5")
        with self.assertRaises(ValueError):
            self.shop.rent_car(1, self.ali, 6)
        self.settings.update("discount_days", "3")
        self.settings.update("discount_percent", "50")
        self.assertEqual(self.shop.rent_car(1, self.ali, 4).total, 58.0)

    def test_rented_by_is_saved(self):
        """The sales data knows who made the rental."""
        rental = self.shop.rent_car(1, self.ali, 2, rented_by="boss")
        self.assertEqual(rental.rented_by, "boss")
        again = RentalShop(FileHandler(self.tmp.name))
        self.assertEqual(again.rentals[0].rented_by, "boss")
        self.assertEqual(again.rentals[0].car_name, "Toyota Yaris")

    def test_out_of_service_car(self):
        """A car that is out of service cannot be rented."""
        self.shop.set_service(2, False)
        self.assertNotIn(2, [c.car_id for c in self.shop.available_cars()])
        with self.assertRaises(ValueError):
            self.shop.rent_car(2, self.ali, 1)
        self.assertEqual(self.shop.status_text(self.shop.find_car(2)),
                         "Out of service")

    def test_fleet_management(self):
        """Add, change the price of and remove a car."""
        car = self.shop.add_car("Audi", "A4", 55.0)
        self.shop.update_price(car.car_id, 60.0)
        self.assertEqual(self.shop.find_car(car.car_id).price_per_day, 60.0)
        self.shop.rent_car(car.car_id, self.ali, 2)
        with self.assertRaises(ValueError):
            self.shop.remove_car(car.car_id)
        self.shop.remove_car(1)
        again = RentalShop(FileHandler(self.tmp.name))
        self.assertEqual(len(again.cars), 5)  # 5 + Audi - Yaris

    def test_removed_cars_are_not_added_again(self):
        """Sample cars are only created on the very first start."""
        for car_id in range(1, 6):
            self.shop.remove_car(car_id)
        again = RentalShop(FileHandler(self.tmp.name))
        self.assertEqual(again.cars, [])

    def test_bad_input(self):
        """Unknown car and bad days are rejected."""
        with self.assertRaises(ValueError):
            self.shop.rent_car(99, self.ali, 2)
        with self.assertRaises(ValueError):
            self.shop.rent_car(1, self.ali, 0)

    def test_rentals_of_customer(self):
        """A customer only sees their own rentals, newest first."""
        other = self.accounts.register_customer("bob", "Bob", "secret1")
        self.shop.rent_car(1, self.ali, 1)
        self.shop.rent_car(2, other, 1)
        self.shop.rent_car(3, self.ali, 1)
        ids = [r.rental_id for r in self.shop.rentals_of("ali")]
        self.assertEqual(ids, [3, 1])


class SalesTests(TempFolderCase):
    """Tests for SalesReport and sales.json."""

    def setUp(self):
        """Make three rentals."""
        super().setUp()
        self.ali = self.accounts.register_customer("ali", "Ali", "secret1")
        self.shop.rent_car(1, self.ali, 2)    # 58.00
        self.shop.rent_car(2, self.ali, 1)    # 39.00
        self.shop.rent_car(3, self.ali, 1)    # 79.00
        self.report = SalesReport(self.handler, self.shop)

    def test_summary(self):
        """Totals, average and best car are correct."""
        data = self.report.summary()
        self.assertEqual(data["rentals"], 3)
        self.assertEqual(data["total_sales"], 176.0)
        self.assertEqual(data["average_per_rental"], 58.67)
        self.assertEqual(data["best_car"], "BMW X3")

    def test_json_file(self):
        """sales.json is written and contains every sale."""
        path = self.report.save_json()
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        self.assertEqual(data["business"], "Daily Car Rental")
        self.assertEqual(len(data["sales"]), 3)
        self.assertEqual(data["sales"][0]["car"], "Toyota Yaris")
        self.assertEqual(data["sales_per_day"][date.today().isoformat()],
                         176.0)

    def test_old_rental_rows_still_load(self):
        """Rentals saved by the older version are not lost."""
        row = ["1", "1", "ali", "Ali", "2", "58.0", "2024-01-01"]
        rental = Rental.from_row(row)
        self.assertEqual(rental.daily_rate, 29.0)
        self.assertEqual(rental.rented_by, "ali")


if __name__ == "__main__":
    unittest.main()
