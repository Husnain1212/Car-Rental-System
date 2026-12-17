"""Settings module: the Settings class (business setup in settings.json)."""

DEFAULTS = {
    "business_name": "Daily Car Rental",
    "currency": "EUR",
    "max_days": 30,
    "discount_days": 7,
    "discount_percent": 10,
}


class Settings:
    """The business settings, saved in data/settings.json."""

    FILENAME = "settings.json"

    def __init__(self, handler):
        """Load the settings (missing or bad values use the defaults)."""
        self.handler = handler
        self.values = dict(DEFAULTS)
        self.load()

    def load(self):
        """Read settings.json and keep only valid values."""
        data = self.handler.read_json(self.FILENAME, {})
        if not isinstance(data, dict):
            return
        for key in DEFAULTS:
            try:
                if key in data:
                    self.values[key] = self.validate(key, data[key])
            except (ValueError, TypeError):
                pass  # keep the default for a bad value

    def save(self):
        """Write the settings to settings.json."""
        self.handler.write_json(self.FILENAME, self.values)

    @staticmethod
    def validate(key, value):
        """Return the cleaned value for a setting, or raise ValueError."""
        if key == "business_name":
            text = str(value).strip()
            if not 1 <= len(text) <= 40:
                raise ValueError("Business name must have 1-40 characters.")
            return text
        if key == "currency":
            text = str(value).strip().upper()
            if not 1 <= len(text) <= 5:
                raise ValueError("Currency must have 1-5 characters.")
            return text
        try:
            number = float(value)
        except (TypeError, ValueError):
            raise ValueError("Please enter a number.") from None
        if key == "discount_percent":
            if not 0 <= number <= 50:
                raise ValueError("Discount must be between 0 and 50 %.")
            return int(number) if number == int(number) else number
        limits = {"max_days": (1, 365), "discount_days": (2, 365)}
        low, high = limits[key]
        if number != int(number) or not low <= number <= high:
            raise ValueError(f"Enter a whole number from {low} to {high}.")
        return int(number)

    def update(self, key, value):
        """Check a new value, store it and save the file."""
        if key not in DEFAULTS:
            raise ValueError(f"Unknown setting: {key}")
        self.values[key] = self.validate(key, value)
        self.save()

    def get(self, key):
        """Return the value of one setting."""
        return self.values[key]

    def money(self, amount):
        """Format an amount with the business currency."""
        return f"{amount:.2f} {self.values['currency']}"

    def describe(self):
        """Return the settings as readable text lines."""
        v = self.values
        return [f"Business name : {v['business_name']}",
                f"Currency      : {v['currency']}",
                f"Max days      : {v['max_days']} days per rental",
                f"Discount      : {v['discount_percent']} % from "
                f"{v['discount_days']} days"]
