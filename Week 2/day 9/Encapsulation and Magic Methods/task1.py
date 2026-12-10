lass Wallet:
    def __init__(self, initial_balance=0):
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative.")
        self.__balance = initial_balance

    @property
    def balance(self):
        return self.__balance

    def deposit(self, amount):
        if amount <= 0:
            print("   Deposit failed: Amount must be positive.")
            return
        self.__balance += amount
        print(f"   Deposited ₹{amount}. New balance: ₹{self.__balance}")

    def withdraw(self, amount):
        if amount <= 0:
            print("   Withdrawal failed: Amount must be positive.")
            return
        if amount > self.__balance:
            print("   Withdrawal failed: Insufficient balance.")
            return
        self.__balance -= amount
        print(f"   Withdrew ₹{amount}. New balance: ₹{self.__balance}")

wallet = Wallet(500)
print("1. Wallet Encapsulation:")
print("   Current balance:", wallet.balance)
wallet.deposit(250)
wallet.withdraw(200)
wallet.withdraw(-50)
try:
    wallet.balance = 9999  # Read-only property raises AttributeError
except AttributeError:
    print("   Direct assignment to wallet.balance blocked (read-only property).")