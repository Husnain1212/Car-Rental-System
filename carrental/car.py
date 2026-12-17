
class Car:
    """A car that can be rented by the day."""

    def __init__(self, car_id, brand, model, price_per_day, in_service=True):
        """Create a car and check the values."""
        if not (brand.strip() and model.strip()):
            raise ValueError("Brand and model are required.")
        if price_per_day <= 0:
            raise ValueError("Price per day must be greater than 0.")
        self.car_id = car_id
        self.brand = brand.strip()
        self.model = model.strip()
        self.price_per_day = price_per_day
        self.in_service = in_service

    def __str__(self):
        """Return a one-line description for the car list."""
        note = "" if self.in_service else " (out of service)"
        return (f"[{self.car_id}] {self.name()} - "
                f"{self.price_per_day:.2f}/day{note}")

    def name(self):
        """Return the brand and model, e.g. 'VW Golf'."""
        return f"{self.brand} {self.model}"

    def calculate_cost(self, days, discount_days=7, discount_percent=0):
        """Return the price for some days (long rentals get a discount)."""
        total = self.price_per_day * days
        if discount_percent and days >= discount_days:
            total *= 1 - discount_percent / 100
        return round(total, 2)

    def set_price(self, new_price):
        """Change the price per day; it must be greater than 0."""
        if new_price <= 0:
            raise ValueError("Price per day must be greater than 0.")
        self.price_per_day = new_price

    def set_in_service(self, in_service):
        """Put the car into service (True) or out of service (False)."""
        self.in_service = bool(in_service)

    def to_row(self):
        """Convert the car to a list for the CSV file."""
        return [self.car_id, self.brand, self.model, self.price_per_day,
                self.in_service]

    @classmethod
    def from_row(cls, row):
        """Create a Car from a CSV row (old files have no 5th column)."""
        in_service = row[4] == "True" if len(row) > 4 else True
        return cls(int(row[0]), row[1], row[2], float(row[3]), in_service)
