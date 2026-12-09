price_per_notebook = 45
notebooks_count = 7
budget = 500

total_cost = price_per_notebook * notebooks_count
max_notebooks = budget // price_per_notebook
remaining_money = budget % price_per_notebook

print("1. Total cost for 7 notebooks:", total_cost)
print("2. Maximum notebooks with 500 rupees:", max_notebooks)
print("3. Remaining money:", remaining_money)