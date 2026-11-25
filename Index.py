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