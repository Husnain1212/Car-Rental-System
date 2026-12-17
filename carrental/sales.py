from datetime import datetime


class SalesReport:
    """Builds the sales report and saves it as data/sales.json."""

    FILENAME = "sales.json"

    def __init__(self, handler, shop):
        """Remember where the data is and which shop to report on."""
        self.handler = handler
        self.shop = shop

    def per_car(self):
        """Return the sales amount per car name."""
        totals = {}
        for rental in self.shop.rentals:
            totals[rental.car_name] = round(
                totals.get(rental.car_name, 0) + rental.total, 2)
        return dict(sorted(totals.items(), key=lambda item: -item[1]))

    def per_day(self):
        """Return the sales amount per day (date of the rental)."""
        totals = {}
        for rental in self.shop.rentals:
            day = rental.start_date.isoformat()
            totals[day] = round(totals.get(day, 0) + rental.total, 2)
        return dict(sorted(totals.items()))

    def summary(self):
        """Return the main numbers of the business."""
        rentals = self.shop.rentals
        total = round(sum(r.total for r in rentals), 2)
        per_car = self.per_car()
        return {
            "rentals": len(rentals),
            "total_sales": total,
            "average_per_rental": round(total / len(rentals), 2)
            if rentals else 0,
            "active_rentals": sum(1 for r in rentals if r.is_active()),
            "best_car": next(iter(per_car), None),
            "cars_in_fleet": len(self.shop.cars),
        }

    def build(self):
        """Return the whole report as a dictionary."""
        settings = self.shop.settings
        return {
            "business": settings.get("business_name"),
            "currency": settings.get("currency"),
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "summary": self.summary(),
            "sales_per_car": self.per_car(),
            "sales_per_day": self.per_day(),
            "sales": [r.to_dict() for r in self.shop.rentals],
        }

    def summary_lines(self):
        """Return the report as text lines for the screen."""
        money = self.shop.settings.money
        data = self.summary()
        lines = [f"Rentals (sales)   : {data['rentals']}",
                 f"Total sales       : {money(data['total_sales'])}",
                 f"Average per rental: {money(data['average_per_rental'])}",
                 f"Active rentals now: {data['active_rentals']}",
                 f"Best car          : {data['best_car'] or '-'}"]
        for car, amount in self.per_car().items():
            lines.append(f"  {car:<22}{money(amount)}")
        return lines

    def save_json(self):
        """Write sales.json and return its path."""
        return self.handler.write_json(self.FILENAME, self.build())
