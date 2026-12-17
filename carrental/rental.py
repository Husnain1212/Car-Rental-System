from datetime import date, timedelta


class Rental:
    """One rental: a customer has a car from today for some days."""

    def __init__(self, rental_id, car_id, car_name, username, customer_name,
                 days, daily_rate, total, start_date=None, rented_by=None):
        """Create a rental record (the start date defaults to today)."""
        if days < 1:
            raise ValueError("A rental must last at least 1 day.")
        self.rental_id = rental_id
        self.car_id = car_id
        self.car_name = car_name
        self.username = username
        self.customer_name = customer_name
        self.days = days
        self.daily_rate = daily_rate
        self.total = total
        self.start_date = start_date or date.today()
        self.rented_by = rented_by or username

    def __str__(self):
        """Return a one-line description of the rental."""
        return (f"Rental #{self.rental_id}: {self.car_name}, "
                f"{self.customer_name}, {self.start_date} to "
                f"{self.due_date()} ({self.days} days), "
                f"total {self.total:.2f}")

    def due_date(self):
        """Return the date when the car is free again."""
        return self.start_date + timedelta(days=self.days)

    def is_active(self, today=None):
        """Return True while the customer still has the car."""
        return (today or date.today()) < self.due_date()

    def to_dict(self):
        """Return the rental as a dictionary for the sales JSON file."""
        return {
            "rental_id": self.rental_id,
            "date": self.start_date.isoformat(),
            "due_date": self.due_date().isoformat(),
            "car_id": self.car_id,
            "car": self.car_name,
            "customer": self.customer_name,
            "username": self.username,
            "days": self.days,
            "daily_rate": self.daily_rate,
            "total": self.total,
            "rented_by": self.rented_by,
            "status": "Active" if self.is_active() else "Finished",
        }

    def to_row(self):
        """Convert the rental to a list for the CSV file."""
        return [self.rental_id, self.car_id, self.car_name, self.username,
                self.customer_name, self.days, self.daily_rate, self.total,
                self.start_date.isoformat(), self.rented_by]

    @classmethod
    def from_row(cls, row):
        """Create a Rental from a CSV row (old 7-column files work too)."""
        if len(row) >= 10:
            return cls(int(row[0]), int(row[1]), row[2], row[3], row[4],
                       int(row[5]), float(row[6]), float(row[7]),
                       date.fromisoformat(row[8]), row[9])
        days, total = int(row[4]), float(row[5])  # old file format
        return cls(int(row[0]), int(row[1]), f"Car {row[1]}", row[2],
                   row[3], days, round(total / days, 2), total,
                   date.fromisoformat(row[6]))
