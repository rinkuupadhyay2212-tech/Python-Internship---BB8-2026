class Account:
    def get_interest_rate(self):
        return 4

class SavingsAccount(Account):
    def get_interest_rate(self):
        return 5.5

class FixedDeposit(Account):
    def get_interest_rate(self):
        return 7.25

accounts = [Account(), SavingsAccount(), FixedDeposit()]
print("\n3. Account Interest Rates:")
for acc in accounts:
    print(f"   {type(acc).__name__}: {acc.get_interest_rate()}%")