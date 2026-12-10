def build_invoice(customer_name, *item_prices, **extra_details):
    total = sum(item_prices)
    print("1. Invoice:")
    print(f"   Customer: {customer_name}")
    print(f"   Total: {total}")
    for key, value in extra_details.items():
        print(f"   {key}: {value}")

build_invoice("Rinku", 250, 400, 150, discount="10%", tax="5%")