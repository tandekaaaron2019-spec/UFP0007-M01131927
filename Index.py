import csv
from datetime import datetime

from Calculations import (
    calculate_consumption,
    calculate_tariff,
    LIFELINE_RATE,
    STANDARD_RATE,
    COOKING_RATE,
    LIFELINE_UNITS,
    STANDARD_BAND_END,
    COOKING_BAND_END,
)
from Appliances import Appliance, Refrigerator, Lighting

CURRENCY = "Rs"
LIFELINE_AVERAGE_LIMIT = 1000.00


# ===== INPUT VALIDATION FUNCTIONS =====
def get_number(prompt, minimum=0, maximum=None, default=None):
    """Ask for a number. If default is given, pressing Enter keeps it."""
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        try:
            value = float(raw)
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue
        if value < minimum:
            print(f"Enter a value of at least {minimum}.")
            continue
        if maximum is not None and value > maximum:
            print(f"Enter a value no greater than {maximum}.")
            continue
        return value


def get_integer(prompt, minimum=1, maximum=None, default=None):
    """Ask for a whole number. If default is given, pressing Enter keeps it."""
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        try:
            value = int(raw)
        except ValueError:
            print("Invalid input. Please enter a whole number.")
            continue
        if value < minimum:
            print(f"Enter a whole number of at least {minimum}.")
            continue
        if maximum is not None and value > maximum:
            print(f"Enter a whole number no greater than {maximum}.")
            continue
        return value


# ===== APPLIANCE FACTORY =====
def make_appliance(name, watts, quantity, hours):
    lowered = name.casefold()
    if "fridge" in lowered or "refrigerator" in lowered:
        return Refrigerator(name, watts, quantity, hours)
    if "light" in lowered or "bulb" in lowered:
        return Lighting(name, watts, quantity, hours)
    return Appliance(name, watts, quantity, hours)


# ===== COLLECT APPLIANCE INFORMATION =====
def collect_appliances():
    appliances = []
    print("\n====== APPLIANCE INFORMATION ======")

    number_of_appliances = get_integer(
        "How many appliance types do you want to enter? "
    )

    for number in range(1, number_of_appliances + 1):
        print(f"\nAppliance {number}")
        name = input("Enter appliance name: ").strip()

        while not name:
            print("Appliance name cannot be empty.")
            name = input("Enter appliance name: ").strip()

        watts = get_number("Enter power rating in watts: ", minimum=0.01)
        quantity = get_integer("Enter quantity: ")
        hours = get_number(
            "Enter estimated operating hours per day: ",
            minimum=0,
            maximum=24,
        )
        appliances.append(make_appliance(name, watts, quantity, hours))

    return appliances


# ===== LIFELINE CHECK =====
def check_lifeline():
    print("\n======== LIFELINE ELIGIBILITY ========")
    print(
        "Enter your household's average monthly "
        "electricity consumption over the last six months."
    )

    average_consumption = get_number(
        "Six-month average monthly consumption (kWh): ",
        minimum=0,
    )
    eligible = average_consumption <= LIFELINE_AVERAGE_LIMIT

    if eligible:
        print("\nEstimated lifeline criteria: MET")
    else:
        print("\nEstimated lifeline criteria: NOT MET")

    print(
        "Important: This is an estimate based on your average "
        "consumption only. Your actual eligibility is decided by "
        "your electricity provider."
    )
    return eligible, average_consumption


# ===== ALLOCATING COST SHARES =====
def allocate_appliance_costs(appliances, total_kwh, total_charge):
    for appliance in appliances:
        if total_kwh > 0:
            share = appliance.monthly_kwh() / total_kwh
            appliance.allocated_cost = total_charge * share
        else:
            appliance.allocated_cost = 0


# ===== DISPLAY HOUSEHOLD REPORT =====
def display_report(
    appliances,
    total_kwh,
    total_charge,
    breakdown,
    lifeline_eligible,
    six_month_average,
):
    print("\n")
    print("            HOME ELECTRICITY REPORT")

    print(f"\nEstimated monthly consumption: {total_kwh:.2f} kWh")
    print(f"Six-month average entered: {six_month_average:.2f} kWh")
    print(
        "Estimated lifeline criterion: "
        + ("MET" if lifeline_eligible else "NOT MET")
    )

    print("\n====== TARIFF BREAKDOWN ======")
    for item in breakdown:
        print(
            f"{item['band']}: "
            f"{item['units']:.2f} kWh x {item['rate']:.2f} "
            f"= {CURRENCY} {item['charge']:,.2f}"
        )
    print(
        f"ESTIMATED HOUSEHOLD ENERGY CHARGE: "
        f"{CURRENCY} {total_charge:,.2f}"
    )
    print("-" * 65)

    print("\n======= APPLIANCE REPORT ======")
    print(
        f"{'APPLIANCE':<18}"
        f"{'DAILY kWh':>12}"
        f"{'MONTHLY kWh':>14}"
        f"{'ALLOCATED ' + CURRENCY.upper():>18}"
    )
    print("-" * 65)

    for appliance in appliances:
        print(
            f"{appliance.name[:17]:<18}"
            f"{appliance.daily_kwh():>12.2f}"
            f"{appliance.monthly_kwh():>14.2f}"
            f"{appliance.allocated_cost:>18,.2f}"
        )
    print("-" * 65)


def display_ranking(appliances):
    print("\n===== HIGHEST CONSUMING APPLIANCES =====")

    ranked = sorted(
        appliances,
        key=lambda item: item.monthly_kwh(),
        reverse=True,
    )

    for position, appliance in enumerate(ranked, start=1):
        print(
            f"{position}. {appliance.name} - "
            f"{appliance.monthly_kwh():.2f} kWh/month"
        )

    print("\nNOTE:")
    print(
        "Individual appliance costs are proportional "
        "allocations of the household energy charge."
    )
    print(
        "They are estimates, not separate appliance "
        "tariff calculations."
    )
    print(
        "The estimated energy excludes VAT, "
        "services and other possible adjustments."
    )
    print("=" * 65)


# ===== SAVE CSV REPORT =====
def save_report(
    appliances,
    total_kwh,
    total_charge,
    breakdown,
    lifeline_eligible,
    six_month_average,
):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"electricity_report_{timestamp}.csv"

    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Record Type",
            "Name",
            "Daily kWh",
            "Monthly kWh",
            f"Rate {CURRENCY}",
            f"Estimated Charge {CURRENCY}",
            "Quantity",
            "Watts",
            "Hours per day",
        ])

        writer.writerow([
            "Household Summary",
            "Total consumption",
            "",
            round(total_kwh, 2),
            "",
            round(total_charge, 2),
            "",
            "",
            "",
        ])

        writer.writerow([
            "Eligibility",
            "Estimated lifeline criterion",
            "",
            "",
            "",
            "MET" if lifeline_eligible else "NOT MET",
            "",
            "",
            "",
        ])

        writer.writerow([
            "Historical Average",
            "Six-month monthly average",
            "",
            round(six_month_average, 2),
            "",
            "",
            "",
            "",
            "",
        ])

        for appliance in appliances:
            writer.writerow([
                "Appliance",
                appliance.name,
                round(appliance.daily_kwh(), 3),
                round(appliance.monthly_kwh(), 3),
                "",
                round(appliance.allocated_cost, 2),
                appliance.quantity,
                appliance.watts,
                appliance.hours,
            ])

        for item in breakdown:
            writer.writerow([
                "Tariff Band",
                item["band"],
                "",
                round(item["units"], 3),
                item["rate"],
                round(item["charge"], 2),
                "",
                "",
                "",
            ])

    print(f"\nReport successfully saved as: {filename}")


# ===== MENU ACTIONS =====
def run_calculator():
    print("\n")
    print("   HOME ELECTRICITY CONSUMPTION CALCULATOR")
    print("=" * 45)

    eligible, average = check_lifeline()
    appliances = collect_appliances()

    total_kwh = calculate_consumption(appliances)
    total_charge, breakdown = calculate_tariff(total_kwh, eligible)
    allocate_appliance_costs(appliances, total_kwh, total_charge)

    display_report(
        appliances,
        total_kwh,
        total_charge,
        breakdown,
        eligible,
        average,
    )
    display_ranking(appliances)

    save = input("\nSave this report to CSV? (y/n): ").strip().lower()
    if save == "y":
        save_report(
            appliances,
            total_kwh,
            total_charge,
            breakdown,
            eligible,
            average,
        )


def print_appliance(appliance):
    print(
        f"{appliance.name}: {appliance.watts:g} W, "
        f"quantity {appliance.quantity}, "
        f"{appliance.hours:g} hours/day"
    )


def manage_appliances(appliance_catalog):
    while True:
        print("\n====== APPLIANCE LIST ======")
        print("1. Add appliance")
        print("2. View appliances")
        print("3. Update appliance")
        print("4. Search appliances")
        print("5. Return to main menu")
        choice = get_integer("Choose an option: ", minimum=1, maximum=5)

        if choice == 1:
            name = input("Enter appliance name: ").strip()
            if not name:
                print("Appliance name cannot be empty.")
                continue
            key = name.casefold()
            if key in appliance_catalog:
                print("That appliance is already in the list.")
                continue

            watts = get_number("Enter power rating in watts: ", minimum=0.01)
            quantity = get_integer("Enter quantity: ")
            hours = get_number(
                "Enter estimated operating hours per day: ",
                minimum=0,
                maximum=24,
            )
            appliance_catalog[key] = make_appliance(name, watts, quantity, hours)
            print(f"Added {name}.")

        elif choice == 2:
            if not appliance_catalog:
                print("The appliance list is empty.")
            else:
                for appliance in appliance_catalog.values():
                    print_appliance(appliance)

        elif choice == 3:
            search_name = input("Enter the appliance name to update: ").strip()
            key = search_name.casefold()
            appliance = appliance_catalog.get(key)
            if appliance is None:
                print("Appliance not found.")
                continue

            new_name = input(
                f"New name [{appliance.name}] (Enter to keep): "
            ).strip()
            new_key = new_name.casefold()
            if new_name and new_key != key and new_key in appliance_catalog:
                print("An appliance with that name already exists.")
                continue

            new_watts = get_number(
                f"New power rating in watts [{appliance.watts:g}] "
                "(Enter to keep): ",
                minimum=0.01,
                default=appliance.watts,
            )
            new_quantity = get_integer(
                f"New quantity [{appliance.quantity}] (Enter to keep): ",
                default=appliance.quantity,
            )
            new_hours = get_number(
                f"New hours per day [{appliance.hours:g}] (Enter to keep): ",
                minimum=0,
                maximum=24,
                default=appliance.hours,
            )

            if new_name:
                appliance.name = new_name
                del appliance_catalog[key]
                appliance_catalog[new_key] = appliance
            appliance.watts = new_watts
            appliance.quantity = new_quantity
            appliance.hours = new_hours
            print(f"Updated {appliance.name}.")

        elif choice == 4:
            query = input("Search appliance name: ").strip().casefold()
            matches = [
                appliance
                for key, appliance in appliance_catalog.items()
                if query in key
            ]
            if matches:
                for appliance in matches:
                    print_appliance(appliance)
            else:
                print("No matching appliances found.")

        else:
            break


def display_tariff_information():
    print("\n====== TARIFF INFORMATION ======")
    print(
        f"Lifeline: first {LIFELINE_UNITS} units at "
        f"{CURRENCY} {LIFELINE_RATE:.2f}"
    )
    print(
        f"Standard: up to {STANDARD_BAND_END} units at "
        f"{CURRENCY} {STANDARD_RATE:.2f}"
    )
    print(
        f"Cooking: {STANDARD_BAND_END + 1}-{COOKING_BAND_END} units at "
        f"{CURRENCY} {COOKING_RATE:.2f}"
    )
    print(
        f"Above {COOKING_BAND_END} units: "
        f"{CURRENCY} {STANDARD_RATE:.2f} per unit"
    )
    print("Rates are estimates and exclude VAT, services, and other adjustments.")


# ===== MAIN PROGRAM =====
def main():
    appliance_catalog = {}
    while True:
        print("\n====== HOME ELECTRICITY MENU ======")
        print("1. Calculate household consumption and charge")
        print("2. View tariff information")
        print("3. Manage appliance list")
        print("4. Exit")
        choice = get_integer("Choose an option: ", minimum=1, maximum=4)

        if choice == 1:
            run_calculator()
        elif choice == 2:
            display_tariff_information()
        elif choice == 3:
            manage_appliances(appliance_catalog)
        else:
            print("Thank you for using the calculator")
            break


if __name__ == "__main__":
    main()