prices = [120, 450, 80, 999, 250, 310, 620, 150, 740, 280]
avg_price = sum(prices) / len(prices)
above_avg = [p for p in prices if p > avg_price]
print("1. Average Price:", avg_price)
print("   Prices above average:", above_avg)