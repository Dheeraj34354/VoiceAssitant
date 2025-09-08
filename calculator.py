# Command-Line Calculator in Python

def add(x, y):
    return x + y

def subtract(x, y):
    return x - y

def multiply(x, y):
    return x * y

def divide(x, y):
    if y == 0:
        return "Error! Division by zero."
    return x / y

def calculator():
    print("=== Command-Line Calculator ===")
    print("Operations: +, -, *, /")
    print("Type 'exit' to quit.")

    while True:
        # Get user input
        num1 = input("\nEnter first number: ")
        if num1.lower() == 'exit':
            print("Calculator closed. Goodbye!")
            break

        try:
            num1 = float(num1)
        except ValueError:
            print("Invalid input! Please enter a number.")
            continue

        op = input("Enter operation (+, -, *, /): ")
        if op not in ['+', '-', '*', '/']:
            print("Invalid operation! Try again.")
            continue

        num2 = input("Enter second number: ")
        try:
            num2 = float(num2)
        except ValueError:
            print("Invalid input! Please enter a number.")
            continue

        # Perform operation
        if op == '+':
            result = add(num1, num2)
        elif op == '-':
            result = subtract(num1, num2)
        elif op == '*':
            result = multiply(num1, num2)
        elif op == '/':
            result = divide(num1, num2)

        print(f"Result: {result}")

if __name__ == "__main__":
    calculator()
