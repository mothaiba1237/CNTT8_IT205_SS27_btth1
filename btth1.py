from abc import ABC, abstractmethod


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, balance=0):
        self.account_number = account_number
        self.owner_name = owner_name
        self.__balance = balance

    @property
    def balance(self):
        return self.__balance

    def _set_balance(self, amount):
        self.__balance = amount

    @property
    def owner_name(self):
        return self.__owner_name

    @owner_name.setter
    def owner_name(self, name):
        self.__owner_name = " ".join(name.strip().upper().split())

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, interest_rate, balance=0):
        super().__init__(account_number, owner_name, balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")

        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")

        penalty = amount * 0.02
        total = amount + penalty

        if total > self.balance:
            raise ValueError("Không đủ số dư.")

        self._set_balance(self.balance - total)
        return penalty

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, credit_limit, balance=0):
        super().__init__(account_number, owner_name, balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")

        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")

        new_balance = self.balance - amount

        if new_balance < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép.")

        self._set_balance(new_balance)


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5_000_000:
            return amount * 0.01
        return 0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    pass


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[VNPay] Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print("Xác thực thanh toán bằng Duck Typing thành công!")


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Viettel Money] Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print("Xác thực thanh toán bằng Duck Typing thành công!")


def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")


accounts = []
current_account = None


def display_account_info(account):
    print("\n--- THÔNG TIN TÀI KHOẢN ---")
    print(f"Loại tài khoản: {type(account).__name__}")
    print(f"Ngân hàng: {account.bank_name}")
    print(f"Số tài khoản: {account.account_number}")
    print(f"Chủ tài khoản: {account.owner_name}")
    print(f"Số dư: {account.balance:,.0f} VND")

    if isinstance(account, SavingsAccount):
        print(f"Lãi suất: {account.interest_rate * 100:.1f}% / năm")

    if isinstance(account, CreditAccount):
        print(f"Hạn mức tín dụng: {account.credit_limit:,.0f} VND")

    print("\nMRO:")
    for cls in type(account).mro():
        print(cls.__name__)


def select_account():
    if not accounts:
        print("Hệ thống chưa có tài khoản nào.")
        return None

    print("\nDanh sách tài khoản:")

    for i, account in enumerate(accounts, start=1):
        print(f"{i}. {account.owner_name} - {account.account_number}")

    try:
        choice = int(input("Chọn tài khoản: "))
        return accounts[choice - 1]
    except (ValueError, IndexError):
        print("Lựa chọn không hợp lệ.")
        return None


while True:
    print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
    print("1. Mở tài khoản mới")
    print("2. Xem thông tin & Kiểm tra MRO")
    print("3. Giao dịch Nạp / Rút tiền")
    print("4. Tích lũy lãi suất")
    print("5. Gộp tài khoản & So sánh")
    print("6. Thanh toán hóa đơn")
    print("7. Thoát chương trình")

    choice = input("Chọn chức năng (1-7): ")

    if choice == "1":
        print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
        print("1. Savings Account")
        print("2. Credit Account")
        print("3. Hybrid Account")

        account_type = input("Chọn loại tài khoản (1-3): ")
        account_number = input("Nhập số tài khoản 10 chữ số: ")

        if not BaseAccount.validate_account_number(account_number):
            print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
            continue

        owner_name = input("Nhập tên chủ tài khoản: ")

        try:
            if account_type == "1":
                interest_rate = float(input("Nhập lãi suất năm: "))
                account = SavingsAccount(account_number, owner_name, interest_rate)

            elif account_type == "2":
                credit_limit = float(input("Nhập hạn mức tín dụng: "))
                account = CreditAccount(account_number, owner_name, credit_limit)

            elif account_type == "3":
                interest_rate = float(input("Nhập lãi suất năm: "))
                account = HybridAccount(account_number, owner_name, interest_rate)

            else:
                print("Loại tài khoản không hợp lệ.")
                continue

            accounts.append(account)
            current_account = account

            print("\nMở tài khoản thành công!")
            print(f"Chủ tài khoản: {account.owner_name}")

        except ValueError as error:
            print(error)

    elif choice == "2":
        if current_account is None:
            print("Hệ thống chưa có thông tin tài khoản.")
            continue

        display_account_info(current_account)

    elif choice == "3":
        if current_account is None:
            print("Hệ thống chưa có thông tin tài khoản.")
            continue

        print("\n--- GIAO DỊCH ---")
        print("1. Nạp tiền")
        print("2. Rút tiền")

        action = input("Chọn giao dịch (1-2): ")

        try:
            amount = float(input("Nhập số tiền: "))

            if action == "1":
                current_account.deposit(amount)

                if isinstance(current_account, DigitalPremiumMixin):
                    cashback = current_account.cashback_reward(amount)

                    if cashback:
                        current_account.deposit(cashback)
                        print(f"Hoàn tiền Premium: {cashback:,.0f} VND")

                print("Nạp tiền thành công!")

            elif action == "2":
                result = current_account.withdraw(amount)

                if isinstance(current_account, SavingsAccount):
                    print(f"Phí phạt rút trước hạn: {result:,.0f} VND")

                print("Rút tiền thành công!")

            print(f"Số dư hiện tại: {current_account.balance:,.0f} VND")

        except ValueError as error:
            print(error)

    elif choice == "4":
        if current_account is None:
            print("Hệ thống chưa có thông tin tài khoản.")
            continue

        if not isinstance(current_account, SavingsAccount):
            print("Tài khoản này không hỗ trợ tính lãi.")
            continue

        interest = current_account.apply_interest()

        print("\n--- TÍNH LÃI ---")
        print(f"Tiền lãi nhận được: {interest:,.0f} VND")
        print(f"Số dư mới: {current_account.balance:,.0f} VND")

    elif choice == "5":
        if len(accounts) < 2:
            print("Cần ít nhất 2 tài khoản để thực hiện.")
            continue

        print("\nChọn tài khoản A")
        account_a = select_account()

        print("\nChọn tài khoản B")
        account_b = select_account()

        if account_a and account_b:
            print("\n--- KẾT QUẢ OVERLOADING ---")

            if account_a < account_b:
                print("Tài khoản A có số dư nhỏ hơn tài khoản B.")
            else:
                print("Tài khoản A không nhỏ hơn tài khoản B.")

            print(f"Tổng số dư hai tài khoản: {account_a + account_b:,.0f} VND")

    elif choice == "6":
        if current_account is None:
            print("Hệ thống chưa có thông tin tài khoản.")
            continue

        print("\n--- THANH TOÁN HÓA ĐƠN ---")
        print("1. VNPay")
        print("2. Viettel Money")

        gateway_choice = input("Chọn cổng thanh toán: ")
        amount = float(input("Nhập số tiền hóa đơn: "))

        if gateway_choice == "1":
            gateway = VNPayGateway()
        elif gateway_choice == "2":
            gateway = ViettelMoneyGateway()
        else:
            gateway = object()

        try:
            process_payment(gateway, current_account, amount)
            print(f"Số dư mới: {current_account.balance:,.0f} VND")
        except ValueError as error:
            print(error)

    elif choice == "7":
        print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
        break

    else:
        print("Lựa chọn không hợp lệ.")