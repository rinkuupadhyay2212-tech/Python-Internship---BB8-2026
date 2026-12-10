def process_order(order):
    print("\n6. Processing Order:")
    try:
        item = order["item"]
        price = order["price"]
    except KeyError as err:
        print(f"   Error: Missing required order key {err}.")
    else:
        print(f"   Order Confirmed -> Item: {item}, Price: ₹{price}")
    finally:
        print("   Processing complete")

process_order({"item": "Mechanical Keyboard", "price": 2999})
process_order({"item": "Mouse"})