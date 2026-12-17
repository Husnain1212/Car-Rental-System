from carrental.car import Car
from carrental.rental import Rental
from carrental.settings import Settings
from carrental.user import ROLE_CUSTOMER

SAMPLE_CARS = [("Toyota", "Yaris", 29.0), ("VW", "Golf", 39.0),
               ("BMW", "X3", 79.0), ("Mercedes", "E-Class", 109.0),
               ("Ford", "Transit", 69.0)]


class RentalShop:
    """Knows the cars and rentals and handles renting."""

    def __init__(self, handler, settings=None):
        """Load the data (add 5 sample cars when cars.csv does not exist)."""
        self.handler = handler
        self.settings = settings or Settings(handler)
        first_run = not handler.exists("cars.csv")
        self.cars = handler.load_cars()
        self.rentals = handler.load_rentals()
        if first_run and not self.cars:
            for brand, model, price in SAMPLE_CARS:
                self.add_car(brand, model, price)

    def find_car(self, car_id):
        """Return the car with this ID, or raise an error."""
        for car in self.cars:
            if car.car_id == car_id:
                return car
        raise ValueError(f"Car {car_id} not found.")

    def current_rental(self, car_id):
        """Return the active rental of a car, or None if nobody has it."""
        for rental in self.rentals:
            if rental.car_id == car_id and rental.is_active():
                return rental
        return None

    def available_cars(self):
        """Return the cars that are in service and not rented now."""
        return [car for car in self.cars
                if car.in_service and self.current_rental(car.car_id) is None]

    def status_text(self, car):
        """Return 'Available', 'Out of service' or who has the car."""
        rental = self.current_rental(car.car_id)
        if rental is not None:
            return (f"Rented until {rental.due_date()} "
                    f"by {rental.customer_name}")
        return "Available" if car.in_service else "Out of service"

    def quote(self, car, days):
        """Return the price of a rental, with the long-rental discount."""
        return car.calculate_cost(days,
                                  self.settings.get("discount_days"),
                                  self.settings.get("discount_percent"))

    def rent_car(self, car_id, customer, days, rented_by=None):
        """Rent a car to a customer account and save the rental."""
        if customer.role != ROLE_CUSTOMER:
            raise ValueError("Only customer accounts can rent a car.")
        max_days = self.settings.get("max_days")
        if not 1 <= days <= max_days:
            raise ValueError(f"Days must be between 1 and {max_days}.")
        car = self.find_car(car_id)
        if not car.in_service:
            raise ValueError(f"Car {car_id} is out of service.")
        if self.current_rental(car_id):
            raise ValueError(f"Car {car_id} is not available.")
        new_id = max((r.rental_id for r in self.rentals), default=0) + 1
        rental = Rental(new_id, car_id, car.name(), customer.username,
                        customer.full_name, days, car.price_per_day,
                        self.quote(car, days), rented_by=rented_by)
        self.rentals.append(rental)
        self.handler.save_rentals(self.rentals)
        return rental

    def rentals_of(self, username):
        """Return all rentals of one customer, newest first."""
        mine = [r for r in self.rentals if r.username == username]
        return sorted(mine, key=lambda r: r.rental_id, reverse=True)

    def add_car(self, brand, model, price_per_day):
        """Add a new car to the fleet and save."""
        new_id = max((c.car_id for c in self.cars), default=0) + 1
        car = Car(new_id, brand, model, price_per_day)
        self.cars.append(car)
        self.handler.save_cars(self.cars)
        return car

    def update_price(self, car_id, new_price):
        """Change the daily price of a car and save."""
        car = self.find_car(car_id)
        car.set_price(new_price)
        self.handler.save_cars(self.cars)
        return car

    def set_service(self, car_id, in_service):
        """Put a car into or out of service and save."""
        car = self.find_car(car_id)
        car.set_in_service(in_service)
        self.handler.save_cars(self.cars)
        return car

    def remove_car(self, car_id):
        """Delete a car from the fleet (not while it is rented)."""
        car = self.find_car(car_id)
        if self.current_rental(car_id):
            raise ValueError("This car is rented right now.")
        self.cars.remove(car)
        self.handler.save_cars(self.cars)
        return car
