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

def COLLECT_appliances():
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
