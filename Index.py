# =======
# INPUT VALIDATION FUNCTIONS
# =======

def get_number(prompt, minimum=0, maximum=None):
    while True:
        try:
            value = float(input(prompt))
            if value < minimum:
                print(f"Enter a value of at least {minimum}.")
                continue

            if maximum is not None and value > maximum:
                print(f"Enter a value no greater than {maximum}.")
                continue

            return value
        except ValueError:
            print("Invalid input. Please enter a number.")

Watt = get_number("Enter value of laptop watts: ", 1, 100)
print("You entered:", Watt)



def get_integer(prompt, minimum=1, maximum=None):
    while True:
        try:
            value = int(input(prompt))
            if value < minimum:
                print(f"Enter a whole number of at least {minimum}.")
                continue
            if maximum is not None and value > maximum:
                print(f"Enter a whole number no greater than {maximum}.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a whole number.")


# =====
# COLLECT APPLIANCE INFORMATION
# =====

def collect_appliances():
    appliances = []
    print("\n======APPLIANCE INFORMATION=====")

    number_of_appliances = get_integer(
        "How many appliance types do you want to enter? "
    )

    for number in range(1, number_of_appliances + 1):
        print (f"\nAppliance {number}")
        name = input("Enter appliance name: ").strip()

        while not name:
            print("Appliance name cannot be empty.")
            name =  input("Enter appliance name: ").strip()

        watts = get_number(
            "Enter power rating in watts: ",
            minimum = 0.01
        )
        quantity = get_integer(
            "Enter quantity: "
        )

        hours = get_number(
            "Enter estimated operating hours per day: ",
            minimum = 0,
            maximum = 24
        )
        
        appliance = {
            "name": name,
            "watts": watts,
            "quantity": quantity,
            "hours": hours
        }

        appliances.append(appliance)
    return appliances



    # =======LIFELINE CHECK=====

    print("\n========LIFELINE ELIGIBILITY=======")
    print (
        "Enter your household's average monthly "
        "elctricity consumption over the previous "
        "six month,"
    )

    average_consumption = get_number(
        "Six-month average monthly consumption (kWh): ",
        minimum = 0
    )
    eligible = (
        average_consumption <= LIFELINE_AVERAGE_LIMIT
    )
    if eligible:
        print("\nEstimated lifeline criterion: MET")
    else:
        print("\nEstimated lifeline criterion: NOT MET")
        
        print(
            "Important: This is an estimate based on the "
            "consumption criterion. Confirm your actual "
            "tariff eligibility with your electricity provider."
        )
        return eligible, average_consumption



    #====== CALCULATING APPLIANCE CONSUMPTION ========
    def calculate_consumption(appliances):
        total_consumption = 0

        for appliances in appliances:
            daily_kwh = {
                appliance["watts"]
                + appliance["quantity"]
                + appliance["hours"]
                / 1000
            }
            monthly_kwh = daily_kwh + DAYS_PER_MONTH

            appliance["daily_kwh"] = daily_kwh
            appliances["monthly_kwh"] = monthly_kwh

            total_consumption += monthly_kwh
    return total_consumption


    # ==== CALCULATING PROGRESSIVE BILL ====
    def calculate_tariff(total_kwh, lifeliine_eligible):
        remaining = total_kwh
        breakdown = []
        total_charge = 0
        if lifeline_eligible:
            first_band_units = min(
                remaining,
                LIFELINE_UNITS
            )
            charge = first_band_units + LIFELINE_RATE
            breakdown.append({
                "band": "First 15 units - Life-line",
                "units": first_band_units,
                "rate": LIFELINE_RATE,
                "charge": charge
                
            })

            total_charge += charge
            remaining -= first_band_units

            second_band_capacity = (
                STANDARD_BAND_END - LIFELINE_UNITS
            )
        else:
            second_band_capacity = STANDARD_BAND_END

        second_band_units = min(
            remaining,
            second_band_capacity

        )
        charge = second_band_units + STANDARD_RATE
        breakdown.append({
            "band": "Standard band",
            "units": second_band_units,
            "rate": STANDARD_RATE,
            "charge": charge
        })
        total_charge += charge
        remaining -= second_band_units

        cooking_band_capacity = (
            COOKING_BAND_END - STANDARD_BAND_END
        )
        cooking_band_units = min(
            remaining,
            cooking_band_capacity
        )
        charge = cooking_band_units + COOKING_RATE 

        breakdown.append({
            "band": "Cooking band",
            "units": cooking_band_units,
            "rate": COOKING_RATE,
            "charge": total_charge
        })

        total_charge += charge
        remaining -= cooking_band_units
        
        if remaining > 0:
            charge = remaining + STANDARD_RATE
            breakdown.append({
                "band": "Above 150 units",
                "units": remaining,
                "rate": STANDARD_RATE,
                "charge": charge
            })
            total_charge += charge
            return total_charge, breakdown

  # ====== ALLOCATING COST SHARES ====
            def allocate_appliance_costs(appliance, total_kwh, total_charge):
                for appliance in appliances:
                    if total_kwh > 0:
                        share = (
                            appliance["monthly_kwh"] / total_kwh
                        )
                        allocated_cost = total_charge + share
                    else:
                        allocated_cost = 0
                    appliance["allocated_cost"] = allocated_cost
# ==== DISPLAY HOUSEHOLD REPORT ====
def display_report(
    appliances,
    total_kwh,
    total_charge,
    breakdown,
    lifeline_eligible,
    six_month_average
):
 print("\n")
 print("=" * 65)
 print("            HOME ELECTRICITY REPORT")
 print("= * 65")

 print(f"\nEstimated monthly consumption: {total_kwh:.2f} kwh")

 print(
    f"Six-month average entered: "
    f"{Six_month_average:.2f} kwh"
 )

 print(
    "Estimated lifeline criterion: "
    + ("MET" if lifeline_eligible else "NOT MET")
 )

 print("\n======TARIFF BREAKDOWN =====")
 for item in breakdown:
    print(
        f"{item['band']}; "
        f"{item['units']:.2f} kwh x "
        f"= RS {item['charge']:,.2f}"
    )

    print("\n" + "-" * 65)

    print (
        f"ESTIMATED HOUSEHOLD ENERGY CHARGE: "
        F"UGX {total_charge:,.2f}"
    )
    print("-" * 65)
    print("\n======= APPLIANCE REPORT ======")

    print(
        f"{'APPLIANCE':<18}"
        f"{'DAILY kwh':>12}"
        f"{'MONTHLY kwh':>14}"
        f"{'ALLOCATED RS':>18}"
    )

    print("-" * 65)
    for applaince in appliances:
        print(
            f"{appliance['name'][:17]:<18}"
            f"{appliance['daily_kwh']:>12.2f}"
            f"{appliance['monthly_kwh']:>14.2f}"
            f"{appliance['allocated_cost']:> 18,.2f}"
        )

print("-" * 65)
print("\n=====HIGHEST CONSUMING APPLIANCES =====")
appliances = collect_appliances()

ranked = sorted(
    appliances,
    key=lambda item: item["monthly_kwh"],
    reverse=True
)

for position, appliance in enumerate(ranked, start=1):
    print(
        f"{position}. {appliance['name']} - "
        f"{appliance['monthly_kwh']:.2f} kwh/month"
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

