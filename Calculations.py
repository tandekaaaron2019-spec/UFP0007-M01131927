
# ===== TARIFF CONFIGURATION =====
DAYS_PER_MONTH = 30

LIFELINE_RATE = 250.0
STANDARD_RATE = 779.0
COOKING_RATE = 412.0

LIFELINE_UNITS = 15
STANDARD_BAND_END = 80
COOKING_BAND_END = 150


# ===== CALCULATING APPLIANCE CONSUMPTION =====
def calculate_consumption(appliances):
    return sum(a.monthly_kwh() for a in appliances)


# ===== CALCULATING PROGRESSIVE BILL =====
def calculate_tariff(total_kwh, lifeline_eligible):
    remaining = total_kwh
    breakdown = []
    total_charge = 0

    if lifeline_eligible:
        first_band_units = min(remaining, LIFELINE_UNITS)
        charge = first_band_units * LIFELINE_RATE
        breakdown.append({
            "band": "First 15 units - Lifeline",
            "units": first_band_units,
            "rate": LIFELINE_RATE,
            "charge": charge
        })
        total_charge += charge
        remaining -= first_band_units

        second_band_capacity = STANDARD_BAND_END - LIFELINE_UNITS
    else:
        second_band_capacity = STANDARD_BAND_END

    second_band_units = min(remaining, second_band_capacity)
    charge = second_band_units * STANDARD_RATE
    breakdown.append({
        "band": "Standard band",
        "units": second_band_units,
        "rate": STANDARD_RATE,
        "charge": charge
    })
    total_charge += charge
    remaining -= second_band_units

    cooking_band_capacity = COOKING_BAND_END - STANDARD_BAND_END
    cooking_band_units = min(remaining, cooking_band_capacity)
    charge = cooking_band_units * COOKING_RATE
    breakdown.append({
        "band": "Cooking band",
        "units": cooking_band_units,
        "rate": COOKING_RATE,
        "charge": charge
    })
    total_charge += charge
    remaining -= cooking_band_units

    if remaining > 0:
        charge = remaining * STANDARD_RATE
        breakdown.append({
            "band": "Above 150 units",
            "units": remaining,
            "rate": STANDARD_RATE,
            "charge": charge
        })
        total_charge += charge

    return total_charge, breakdown

