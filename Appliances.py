from Calculations import DAYS_PER_MONTH


class Appliance:
    """Parent class: any household appliance."""

    def __init__(self, name, watts, quantity, hours):
        self.name = name
        self.watts = watts
        self.quantity = quantity
        self.hours = hours
        self.allocated_cost = 0   # filled in later by allocate_appliance_costs

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        value = str(value).strip()
        if not value:
            raise ValueError("Name cannot be empty.")
        self._name = value

    @property
    def watts(self):
        return self._watts

    @watts.setter
    def watts(self, value):
        if value <= 0:
            raise ValueError("Watts must be greater than 0.")
        self._watts = value

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if not isinstance(value, int) or value < 1:
            raise ValueError("Quantity must be a whole number of at least 1.")
        self._quantity = value

    @property
    def hours(self):
        return self._hours

    @hours.setter
    def hours(self, value):
        if value < 0 or value > 24:
            raise ValueError("Hours must be between 0 and 24.")
        self._hours = value

    def daily_kwh(self):
        return self.watts * self.quantity * self.hours / 1000

    def monthly_kwh(self):
        return self.daily_kwh() * DAYS_PER_MONTH

    def describe(self):
        return f"{self.name}: {self.monthly_kwh():.2f} kWh/month"


class Refrigerator(Appliance):
    """Child class: a fridge compressor only runs part of the time."""
    DUTY_CYCLE = 0.4

    def daily_kwh(self):
        return super().daily_kwh() * self.DUTY_CYCLE


class Lighting(Appliance):
    """Child class: labels itself as lighting."""

    def describe(self):
        return f"[Lighting] {super().describe()}"