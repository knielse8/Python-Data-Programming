import sys
import db
from business import CakeOrder
from datetime import datetime

# Valid choices for cake size and frosting
VALID_SIZES = ["full", "half", "quarter", "eighth"]
VALID_FROSTINGS = ["buttercream", "whipped"]

def prompt_nonempty(prompt_text):
    """Prompt user for input until a non-empty value is entered."""
    while True:
        v = input(prompt_text).strip()
        if v:
            return v
        print("Value Cannot Be Empty. Please Try Again.")

def validate_date_mmddyyyy(date_str):
    """
    Validate user-entered date in MM-DD-YYYY format.
    Returns (True, ISO-date string) if valid, else (False, error message).
    """
    try:
        dt = datetime.strptime(date_str, "%m-%d-%Y")
        return True, dt.strftime("%Y-%m-%d")  # Convert to ISO format for storage
    except ValueError:
        return False, "Invalid date. Use MM-DD-YYYY (e.g. 12-25-2025)."

def validate_time_ampm(time_str):
    """Check if string matches HH:MM AM/PM format. Returns True/False."""
    try:
        datetime.strptime(time_str, "%I:%M %p")
        return True
    except ValueError:
        return False

def add_order_ui():
    """UI flow for adding a new cake order."""
    print("\n--- Add Cake Order ---")
    # Prompt for basic customer info
    phone = prompt_nonempty("Phone Number: ")
    first = prompt_nonempty("First Name: ")
    last = prompt_nonempty("Last Name: ")

    # Validate cake size
    while True:
        size_input = input(f"Cake Size ({'/'.join([s.title() for s in VALID_SIZES])}): ").strip().lower()
        if size_input in VALID_SIZES:
            size = size_input
            break
        print("Invalid cake size. Please enter one of: " + ", ".join(VALID_SIZES).title())

    # Validate frosting type
    while True:
        frosting_input = input(f"Frosting ({'/'.join([f.title() for f in VALID_FROSTINGS])}): ").strip().lower()
        if frosting_input in VALID_FROSTINGS:
            frosting = frosting_input
            break
        print("Invalid frosting type. Please enter one of: " + ", ".join(VALID_FROSTINGS).title())

    # Validate due date (MM-DD-YYYY)
    while True:
        due_input = input("Due Date (MM-DD-YYYY): ").strip()
        ok, result = validate_date_mmddyyyy(due_input)
        if ok:
            due_iso = result  # Store ISO YYYY-MM-DD
            break
        print(result)

    # Validate pick-up time (HH:MM AM/PM)
    while True:
        pickup_input = input("Pick-Up Time (HH:MM AM/PM): ").strip()
        if validate_time_ampm(pickup_input):
            pickup = pickup_input  # Keep user-friendly AM/PM string
            break
        print("Invalid time format. Please enter time as HH:MM AM/PM (for example: 02:30 PM).")

    # Optional design details and cake message
    design = input("Design Details (Short): ").strip()
    message = input("Cake Message (For Top Of Cake): ").strip()

    # Create CakeOrder object
    order = CakeOrder(
        phoneNumber=phone,
        firstName=first,
        lastName=last,
        cakeSize=size,
        frosting=frosting,
        dueDate=due_iso,
        pickUpTime=pickup,
        designDetails=design,
        cakeMessage=message
    )

    # Save to database
    db.insert_order(order)
    print("\nOrder Saved. Here's A Summary:")
    print(order.short_display())

def view_all_ui():
    """UI flow to view all orders, with option to see full details by ID."""
    print("\n--- All Cake Orders ---")
    orders = db.get_all_orders()
    if not orders:
        print("No Orders Found.")
        return

    # Show short summaries with spacer lines
    for o in orders:
        print(o.short_display())

    # Optionally view full details of a specific order
    see_id = input("\nEnter Order ID To See Full Details (Or Press Enter To Return): ").strip()
    if see_id:
        if see_id.isdigit():
            oid = int(see_id)
            matched = [o for o in orders if o.orderID == oid]
            if matched:
                print("\n" + matched[0].full_display())
            else:
                print("Order ID Not In List.")
        else:
            print("Invalid ID Input.")

def search_ui():
    """UI flow to search orders by Order ID or phone number (partial allowed)."""
    q = input("\nEnter Order ID Or Phone (Partial Allowed): ").strip()
    if not q:
        print("Search Cancelled.")
        return

    results = db.find_orders_by_customer(q)
    if not results:
        print("No Matching Orders.")
        return

    print(f"Found {len(results)} Result(s):")
    for o in results:
        print(o.short_display())

def update_pickup_ui():
    """UI flow to update the pick-up time for an order."""
    print("\n--- Update Pick-Up Time ---")
    oid_raw = input("Enter Order ID To Update: ").strip()
    if not oid_raw.isdigit():
        print("Invalid Order ID.")
        return
    oid = int(oid_raw)

    # Validate new pick-up time
    while True:
        new_time_input = input("New Pick-Up Time (HH:MM AM/PM): ").strip()
        if not new_time_input:
            print("No Time Entered. Aborting.")
            return
        if validate_time_ampm(new_time_input):
            # Format time to HH:MM AM/PM consistently
            new_time = datetime.strptime(new_time_input, "%I:%M %p").strftime("%I:%M %p")
            break
        print("Invalid time format. Please enter as HH:MM AM/PM (e.g. 02:30 PM).")

    # Confirm update
    confirm = input("Are You Sure You Want To Set This Pick-Up Time? (Y/N): ").strip().lower()
    if confirm in ("y", "yes"):
        db.update_pickup_time(oid, new_time)
        print(f"\nNew Pick Up Time: {new_time}")
    else:
        print("Update Cancelled.")

def delete_ui():
    """UI flow to cancel/delete an order by Order ID."""
    print("\n--- Cancel Order ---")
    oid_raw = input("Enter Order ID To Cancel: ").strip()
    if not oid_raw.isdigit():
        print("Invalid Order ID. Aborting.")
        return
    oid = int(oid_raw)

    # Require explicit confirmation
    confirm = input(f"Type CANCEL To Confirm Cancellation Of Order {oid}: ").strip()
    if confirm.upper() == "CANCEL":
        db.delete_order(oid)
        print("\nORDER CANCELLED.")
    else:
        print("Cancellation Aborted.")

def show_menu():
    """Display main menu options to the user."""
    print("""
=== Kayla Cakes Order Menu ===
1) View All Orders
2) Search Orders (By Order ID Or Phone #)
3) Place A New Order
4) Update Pick-Up Time
5) Cancel An Existing Order
6) Exit
""")

def main():
    """Main program loop: initialize DB, show menu, handle user commands."""
    db.init_db()
    print("Welcome To Kayla Cakes Order App!")
    while True:
        show_menu()
        choice = input("Choose (1-6): ").strip()
        if choice.isdigit():
            c = int(choice)
            if c == 1:
                view_all_ui()
            elif c == 2:
                search_ui()
            elif c == 3:
                add_order_ui()
            elif c == 4:
                update_pickup_ui()
            elif c == 5:
                delete_ui()
            elif c == 6:
                print("Goodbye!")
                sys.exit(0)
            else:
                print("Please Choose A Valid Menu Number 1-6.")
        else:
            # Allow 'exit' or 'quit' as text commands
            if choice.lower() in ("exit", "quit"):
                print("Exiting. Goodbye!")
                sys.exit(0)
            else:
                print("Invalid Input. Enter 1-6 Or 'Exit'.")

if __name__ == "__main__":
    main()
