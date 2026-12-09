from .accounts import Account


class Bank:
    def __init__(self):
        self.accounts = {}
        self.log = []

    def open(self, owner, balance=0):
        self.accounts[owner] = Account(owner, balance)
        return self.accounts[owner]

    def transfer(self, src, dst, amount):
        a, b = self.accounts[src], self.accounts[dst]
        b.deposit(amount)
        a.withdraw(amount)
        self.log.append((src, dst, amount))

    def total(self):
        return sum(acc.balance for acc in self.accounts.values())
