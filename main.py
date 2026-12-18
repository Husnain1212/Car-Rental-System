import os
import sys
from getpass import getpass
from types import SimpleNamespace



def read_int(prompt):
    """Ask until the user types a whole number."""
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")


def read_float(prompt):
    """Ask until the user types a number."""
    while True:
        try:
            return float(input(prompt).replace(",", "."))
        except ValueError:
            print("Please enter a number, for example 49.90")


def ask_yes(prompt):
    """Ask a yes/no question; bring back True for yes."""
    return input(prompt + " (yes/no): ").strip().lower() in ("yes", "y")


def read_new_password():
    """Ask for a new password two times and return it."""
    password = getpass("Password (min 6 characters): ")
    if getpass("Repeat password: ") != password:
        raise ValueError("The passwords do not match.")
    return password


def car_line(app, car):
    """Return a car with its price per day and its current status."""
    price = app.settings.money(car.price_per_day)
    status = app.shop.status_text(car)
    return f"[{car.car_id}] {car.name()} - {price}/day - {status}"


def finish_rental(app, customer, rented_by):
    """Ask car and days, show the price, confirm, rent, update sales.json."""
    car = app.shop.find_car(read_int("Car ID: "))
    status = app.shop.status_text(car)
    if status != "Available":
        raise ValueError(f"{car.name()} is not available: {status}.")
    days = read_int("Number of days: ")
    if days < 1:
        raise ValueError("Days must be at least 1.")
    total = app.shop.quote(car, days)
    print(f"{car.name()} for {days} day(s): {app.settings.money(total)}")
    if not ask_yes("Confirm the rental?"):
        print("Cancelled.")
        return
    rental = app.shop.rent_car(car.car_id, customer, days, rented_by)
    app.report.save_json()
    print("Done!", rental)


# - renter menu -
def rent_as_customer(app, user):
    """The customer picks a free car and rents it for themselves."""
    cars = app.shop.available_cars()
    if not cars:
        print("Sorry, no cars are available right now.")
        return
    for car in cars:
        print(car_line(app, car))
    finish_rental(app, user, user.username)


def my_rentals(app, user):
    """Show the rentals of the signed-in customer."""
    rentals = app.shop.rentals_of(user.username)
    if not rentals:
        print("You have no rentals yet.")
    for rental in rentals:
        print(rental)


# - admin menu -
def rent_as_admin(app, user):
    """The admin sees all cars and rents one for a customer."""
    for car in app.shop.cars:
        print(car_line(app, car))
    customer = app.accounts.find_user(input("Customer username: "))
    if customer is None:
        raise ValueError("Customer not found.")
    finish_rental(app, customer, user.username)


def sales_report(app, user):
    """Show the sales report and save it as data/sales.json."""
    print("\n".join(app.report.summary_lines()))
    print("Saved to:", app.report.save_json())


def show_settings(app):
    """Show the business settings."""
    print("\n".join(app.settings.describe()))


def change_setting(app, key, label):
    """Ask for a new value of one setting and save it."""
    app.settings.update(key, input(f"New {label}: "))
    print("Saved.")


def change_discount(app):
    """Change the long-rental discount (days and percent)."""
    app.settings.update("discount_days",
                        input("Discount starts from how many days: "))
    app.settings.update("discount_percent", input("Discount in percent: "))
    print("Saved.")


def add_car(app):
    """Add a new car to the stock."""
    brand = input("Brand: ")
    model = input("Model: ")
    price = read_float("Price per day: ")
    print("Added:", app.shop.add_car(brand, model, price))


def change_price(app):
    """Change the price per day of a car."""
    for car in app.shop.cars:
        print(car_line(app, car))
    car = app.shop.update_price(read_int("Car ID: "),
                                read_float("New price per day: "))
    print("Updated:", car)


def change_service(app):
    """Put a car into or out of service."""
    for car in app.shop.cars:
        print(car_line(app, car))
    car_id = read_int("Car ID: ")
    in_service = ask_yes("Put the car into service? (no = out of service)")
    print("Updated:", app.shop.set_service(car_id, in_service))


def remove_car(app):
    """Remove a car from the fleet."""
    for car in app.shop.cars:
        print(car_line(app, car))
    print("Removed:", app.shop.remove_car(read_int("Car ID: ")))


SETUP_ENTRIES = [
    ("Show settings", show_settings),
    ("Business name",
     lambda app: change_setting(app, "business_name", "business name")),
    ("Currency", lambda app: change_setting(app, "currency", "currency")),
    ("Max days per rental",
     lambda app: change_setting(app, "max_days", "maximum days")),
    ("Long-rental discount", change_discount),
    ("Add a car", add_car),
    ("Change car price", change_price),
    ("Car in / out of service", change_service),
    ("Remove a car", remove_car),
]


def run_setup(app, user):
    """The setup menu of the admin: business settings and the fleet."""
    while True:
        print("\n----- Setup -----")
        for number, (label, _) in enumerate(SETUP_ENTRIES, start=1):
            print(f"{number}. {label}")
        print("0. Back")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice.isdigit() and 1 <= int(choice) <= len(SETUP_ENTRIES):
            try:
                SETUP_ENTRIES[int(choice) - 1][1](app)
            except ValueError as error:
                print(f"Error: {error}")
        else:
            print("Invalid choice, try again.")



def menu_for(user):
    """Return the menu of this user: the admin has more options."""
    if user.is_admin():
        return [("Rent a car for a customer", rent_as_admin),
                ("Sales report (sales.json)", sales_report),
                ("Setup", run_setup)]
    return [("Rent a car", rent_as_customer), ("My rentals", my_rentals)]


def run_session(app, user):
    """Show the menu for the logged-in user until they log out."""
    entries = menu_for(user)
    while True:
        name = app.settings.get("business_name")
        print(f"\n===== {name} - {user.full_name} ({user.role}) =====")
        for number, (label, _) in enumerate(entries, start=1):
            print(f"{number}. {label}")
        print("0. Logout")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice.isdigit() and 1 <= int(choice) <= len(entries):
            try:
                entries[int(choice) - 1][1](app, user)
            except ValueError as error:
                print(f"Error: {error}")
        else:
            print("Invalid choice, try again.")


def first_run_setup(app):
    """First start: create the admin account and name the business."""
    print("First start: set up your rental business.")
    for key, label in (("business_name", "Business name"),
                       ("currency", "Currency")):
        current = app.settings.get(key)
        text = input(f"{label} (Enter = {current}): ").strip()
        if text:
            try:
                app.settings.update(key, text)
            except ValueError as error:
                print(f"Error: {error} Keeping {current}.")
    print("Now create the administrator account.")
    while True:
        try:
            username = input("Admin username: ")
            app.accounts.create_admin(username, "Administrator",
                                      read_new_password())
            print("Administrator created.")
            return
        except ValueError as error:
            print(f"Error: {error}")


def register(app):
    """Let a new person create a customer account."""
    username = input("Choose a username: ")
    name = input("Full name: ")
    app.accounts.register_customer(username, name, read_new_password())
    print("Account created. You can now log in.")


def login(app):
    """Ask for username and password (3 tries) return the user or None."""
    for _ in range(3):
        username = input("Username: ")
        try:
            return app.accounts.authenticate(username, getpass("Password: "))
        except ValueError as error:
            print(f"Error: {error}")
    return None


def run(app):
    """Show the start screen until the user chooses Exit."""
    if not app.accounts.has_users():
        first_run_setup(app)
    app.report.save_json()  # sales.json always exists for the admin
    while True:
        name = app.settings.get("business_name")
        print(f"\n===== {name} =====\n1. Login\n2. Register as customer"
              "\n0. Exit")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                user = login(app)
                if user:
                    run_session(app, user)
            elif choice == "2":
                register(app)
            elif choice == "0":
                print("Goodbye!")
                return
            else:
                print("Invalid choice, try again.")
        except ValueError as error:
            print(f"Error: {error}")


def main():
    """Fix the import path, load the data and start the program."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from carrental.accounts import Accounts
    from carrental.sales import SalesReport
    from carrental.settings import Settings
    from carrental.shop import RentalShop
    from carrental.storage import FileHandler
    try:
        handler = FileHandler()
        settings = Settings(handler)
        shop = RentalShop(handler, settings)
        app = SimpleNamespace(
            handler=handler, settings=settings, shop=shop,
            accounts=Accounts(handler), report=SalesReport(handler, shop))
        run(app)
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
    except OSError as error:
        print(f"File problem: {error}")


if __name__ == "__main__":
    main()
