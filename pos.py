import json
import os
from datetime import datetime

# --- Constants ---
DATA_DIR = 'data'
PRODUCTS_FILE = os.path.join(DATA_DIR, 'products.json')
SALES_FILE = os.path.join(DATA_DIR, 'sales.json')

# --- Global State ---
current_sale = []

# --- File I/O and Data Persistence ---

def ensure_data_files_exist():
    """Ensures that the data directory and necessary JSON files exist."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    if not os.path.exists(PRODUCTS_FILE):
        with open(PRODUCTS_FILE, 'w') as f: json.dump([], f)
    if not os.path.exists(SALES_FILE):
        with open(SALES_FILE, 'w') as f: json.dump([], f)

def load_products():
    """Loads products from products.json, robustly handling errors."""
    try:
        with open(PRODUCTS_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_products(products):
    """Saves products to products.json."""
    with open(PRODUCTS_FILE, 'w') as f:
        json.dump(products, f, indent=4)

def load_sales():
    """Loads sales from sales.json, robustly handling errors."""
    try:
        with open(SALES_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_sales(sales):
    """Saves sales to sales.json."""
    with open(SALES_FILE, 'w') as f:
        json.dump(sales, f, indent=4)

# --- Product Management ---

def view_products():
    """Displays all products."""
    products = load_products()
    if not products:
        print("\nNo products found.")
        return
    print("\n--- Product List ---")
    for product in products:
        print(f"ID: {product['id']}, Name: {product['name']}, Price: ${product['price']:.2f}")
    print("--------------------\n")

def add_product():
    """Prompts user for product details and adds it."""
    name = input("Enter product name: ")
    while True:
        try:
            price_str = input(f"Enter price for {name}: ")
            price = float(price_str)
            break
        except ValueError:
            print("Invalid price. Please enter a number.")

    products = load_products()
    new_id = max([p.get('id', 0) for p in products], default=0) + 1
    products.append({'id': new_id, 'name': name, 'price': price})
    save_products(products)
    print(f"\nProduct '{name}' added successfully with ID {new_id}.")

# --- Transaction Management ---

def start_new_sale():
    """Clears the current sale to start a new one."""
    global current_sale
    current_sale = []
    print("\nNew sale started.")

def add_product_to_sale():
    """Interactively adds a product to the current sale."""
    products = load_products()
    if not products:
        print("\nCannot add products as none are defined. Please add products first.")
        return

    view_products()
    while True:
        try:
            product_id_str = input("Enter Product ID to add (or 'done' to finish): ")
            if product_id_str.lower() == 'done':
                break

            product_id = int(product_id_str)
            product = next((p for p in products if p['id'] == product_id), None)

            if product:
                current_sale.append(product)
                print(f"Added '{product['name']}' to sale.")
            else:
                print("Product ID not found. Please try again.")
        except ValueError:
            print("Invalid input. Please enter a numerical ID.")

def view_current_sale():
    """Displays items in the current sale and the total."""
    if not current_sale:
        print("\nCurrent sale cart is empty.")
        return

    print("\n--- Current Sale Cart ---")
    total = sum(item['price'] for item in current_sale)
    for item in current_sale:
        print(f"  - {item['name']}: ${item['price']:.2f}")
    print("-------------------------")
    print(f"Total: ${total:.2f}\n")

def record_sale():
    """Finalizes and records the current sale."""
    global current_sale
    if not current_sale:
        print("\nCannot record an empty sale.")
        return False # Indicate sale was not recorded

    sales = load_sales()
    total_price = sum(item['price'] for item in current_sale)
    sale_record = {
        'sale_id': len(sales) + 1,
        'timestamp': datetime.now().isoformat(),
        'items': current_sale,
        'total_price': total_price
    }
    sales.append(sale_record)
    save_sales(sales)

    print(f"\nSale recorded successfully! Total: ${total_price:.2f}")
    current_sale = [] # Reset for the next sale
    return True # Indicate sale was recorded

# --- Sales Reporting ---

def view_sales_report():
    """Displays a formatted report of all past sales."""
    sales = load_sales()
    if not sales:
        print("\nNo sales have been recorded yet.")
        return

    print("\n--- Sales Report ---")
    grand_total = 0
    for sale in sales:
        print(f"\nSale ID: {sale['sale_id']} | Timestamp: {sale['timestamp']}")
        print("Items:")
        for item in sale['items']:
            print(f"  - {item['name']}: ${item['price']:.2f}")
        print(f"Sale Total: ${sale['total_price']:.2f}")
        print("-" * 25)
        grand_total += sale['total_price']
    print(f"--- End of Report | Grand Total All Sales: ${grand_total:.2f} ---\n")

# --- CLI Menus ---

def sale_menu():
    """Handles the user flow for an active sale."""
    start_new_sale()
    while True:
        print("\n--- Sale in Progress ---")
        print("1. Add Product to Cart")
        print("2. View Cart")
        print("3. Finalize and Record Sale")
        print("4. Cancel Sale")
        choice = input("Choose an option: ")

        if choice == '1':
            add_product_to_sale()
        elif choice == '2':
            view_current_sale()
        elif choice == '3':
            if record_sale():
                break # Exit sale menu on successful recording
        elif choice == '4':
            print("\nSale cancelled.")
            global current_sale
            current_sale = [] # Clear cart
            break
        else:
            print("\nInvalid choice, please try again.")

def product_menu():
    """Handles the user flow for product management."""
    while True:
        print("\n--- Product Management ---")
        print("1. View All Products")
        print("2. Add New Product")
        print("3. Back to Main Menu")
        choice = input("Choose an option: ")

        if choice == '1':
            view_products()
        elif choice == '2':
            add_product()
        elif choice == '3':
            break
        else:
            print("\nInvalid choice, please try again.")

def setup_initial_products():
    """Creates dummy products if none exist, for first-time use."""
    products = load_products()
    if not products:
        print("No products found. Adding initial products for demonstration.")
        initial_products = [
            {'id': 1, 'name': 'Coffee', 'price': 2.50},
            {'id': 2, 'name': 'Tea', 'price': 2.00},
            {'id': 3, 'name': 'Sandwich', 'price': 5.00}
        ]
        save_products(initial_products)

def main():
    """Main function to run the POS CLI."""
    ensure_data_files_exist()
    setup_initial_products()

    print("\nWelcome to the Command-Line POS System!")
    while True:
        print("\n--- Main Menu ---")
        print("1. Start New Sale")
        print("2. Product Management")
        print("3. View Sales Report")
        print("4. Exit")
        choice = input("Choose an option: ")

        if choice == '1':
            sale_menu()
        elif choice == '2':
            product_menu()
        elif choice == '3':
            view_sales_report()
        elif choice == '4':
            print("\nExiting POS System. Goodbye!")
            break
        else:
            print("\nInvalid choice, please try again.")

if __name__ == '__main__':
    main()
