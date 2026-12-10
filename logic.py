from PyQt6.QtWidgets import *
from gui import *
import csv

class Logic(QMainWindow, Ui_OrderTicket):
    """
    Handling logic for OrderTicket GUI, look up customer, validate input, calculate total and CSV file storage.
    """
    BOTTLE_PRICE = 8.00
    GALLON_PRICE = 60.00
    FEE = 10.00
    LINCOLN_FREE = 5
    OMAHA_FREE = 10
    GALLON_FREE = 1
    CSV_FILE = "orders.csv"

    def __init__(self) -> None:
        """
        Initialize the GUI, default attributes, customer data, and button connections.
        """
        super().__init__()
        self.setupUi(self)
        self.__orders = {}
        self.__bottles = 0
        self.__gallons = 0
        self.__totals = 0.00
        self.__subtotal = 0.00
        self.__fee = 0.00
        self.confirm_label.setText("")
        self.load_orders()

        self.check_button.clicked.connect(self.check_customer)
        self.add_button.clicked.connect(self.add_to_cart)
        self.submit_button.clicked.connect(self.submit_order)
        self.clear_button.clicked.connect(self.clear_form)
        self.name_input.textChanged.connect(self.clear_name_reminder)

    def load_orders(self) -> None:
        """
        Load customer records from CSV. Initializes empty dictionary if needed.
        """
        try:
            with open(Logic.CSV_FILE, "r", newline="") as file:
                reader = csv.reader(file)
                next(reader, None)
                for row in reader:
                    if len(row) >= 7:
                        self.__orders[row[0].strip()] = {
                            'name': row[1].strip(),
                            'area': row[2].strip(),
                            'street': row[3].strip(),
                            'city': row[4].strip(),
                            'zip': row[5].strip(),
                            'contact': row[6].strip()
                        }
        except FileNotFoundError:
            self.__orders = {}

    def validate_phone(self) -> str| None:
        """
        Clean phone number format and validate it.
        """
        phone = self.phone_input.text().strip()
        phone = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
        if len(phone) != 10 or not phone.isdigit():
            return None
        else:
            return phone

    def check_customer(self) -> None:
        """
        Look customer up by phone number. Autofill saved info for returning customer.
        """
        phone = self.validate_phone()
        if phone is None:
            self.status_label.setText("Please enter a valid phone number!")
            return

        if phone in self.__orders:
            customer = self.__orders[phone]
            self.status_label.setText(f"Welcome back {customer['name']}, please continue with your order!")
            self.name_input.setText(customer['name'])
            self.street_input.setText(customer['street'])
            self.city_input.setText(customer['city'])
            self.zip_input.setText(customer['zip'])

            if customer['area'] == "Lincoln":
                self.lincoln_button.setChecked(True)
            else:
                self.omaha_button.setChecked(True)

            if customer['contact'] == "Call":
                self.call_button.setChecked(True)
            else:
                self.text_button.setChecked(True)

            self.delivery_group_box.setEnabled(False)
            self.bottle_spinbox.setFocus()

        else:
            self.name_input.clear()
            self.street_input.clear()
            self.city_input.clear()
            self.zip_input.clear()
            self.delivery_group_box.setEnabled(True)
            self.status_label.setText("New customer! Please enter your name and delivery info!")
            self.name_input.setFocus()

    def get_delivery_area(self) -> str| None:
        """
        Retrieve selected delivery area
        :return: "Lincoln", "Omaha", or None
        """
        if self.lincoln_button.isChecked():
            return "Lincoln"
        elif self.omaha_button.isChecked():
            return "Omaha"
        else:
            return None

    def get_contact_method(self) -> str| None:
        """
        Retrieve selected contact method
        :return: "Text", "Call" or None
        """
        if self.call_button.isChecked():
            return "Call"
        elif self.text_button.isChecked():
            return "Text"
        else:
            return None

    def add_to_cart(self) -> None:
        """
        Validate delivery area and quantity, update cart and order summary display.
        """
        area = self.get_delivery_area()
        if area is None:
            self.confirm_label.setText("Please select a delivery area")
            self.lincoln_button.setFocus()
            return

        self.__bottles = self.bottle_spinbox.value()
        self.__gallons = self.gallon_spinbox.value()
        if self.__bottles == 0 and self.__gallons == 0:
            self.confirm_label.setText("Please select size and order quantity!")
            self.bottle_spinbox.setFocus()
            self.update_summary()
            return

        self.update_summary()
        self.confirm_label.setText("")
        self.add_button.setText("UPDATE CART")

    def update_summary(self) -> None:
        """
        Calculate subtotal, delivery fee, total. Update Order Summary labels.
        """
        self.__subtotal =  self.__bottles * self.BOTTLE_PRICE + self.__gallons * self.GALLON_PRICE
        self.__fee = 0.00

        if self.__subtotal > 0:
            if self.lincoln_button.isChecked():
                if self.__bottles >= self.LINCOLN_FREE or self.__gallons >= self.GALLON_FREE:
                    self.__fee = 0.00
                else:
                    self.__fee = self.FEE
            elif self.omaha_button.isChecked():
                if self.__bottles >= self.OMAHA_FREE or self.__gallons >= self.GALLON_FREE:
                    self.__fee = 0.00
                else:
                    self.__fee = self.FEE

        self.__totals = self.__subtotal + self.__fee
        self.quantity_label.setText(f" 16 oz: {self.__bottles}          |          1 Gallon: {self.__gallons}")
        self.subtotal_amount_label.setText(f"${self.__subtotal:.2f}")
        self.fee_amount_label.setText(f"${self.__fee:.2f}")
        self.total_amount_label.setText(f"${self.__totals:.2f}")

    def save_orders(self, phone:str, name:str, area:str, street:str, city:str, zip_code:str, contact:str, instruction:str) -> None:
        """
        Append a completed order record to CSV file.
        :param phone: 10-digit phone number
        :param name: full name
        :param area: select between "Lincoln", "Omaha"
        :param street: address for delivery
        :param city: city for delivery
        :param zip_code: zip code for delivery
        :param contact: preferred contact method for delivery
        :param instruction: special instruction for order/delivery

        Get help from Gemini AI for this section to append to CSV file.
        """
        file_exists = True
        try:
            with open(Logic.CSV_FILE, "r", newline=""):
                pass
        except FileNotFoundError:
            file_exists = False

        try:
            with open(Logic.CSV_FILE, "a", newline="") as file:
                writer = csv.writer(file)
                if not file_exists:
                    writer.writerow(["Phone", "Name", "Area", "Street", "City", "Zipcode", "Contact", "Bottles", "Gallons", "Instruction", "Subtotal", "Fee", "Total"])
                writer.writerow([phone, name, area, street, city, zip_code, contact, self.__bottles, self.__gallons, instruction, f"{self.__subtotal:.2f}", f"{self.__fee:.2f}", f"{self.__totals:.2f}"])
        except OSError:
            self.confirm_label.setText("Can't open file!")

    def submit_order(self) -> None:
        """
        Validate customer and order input, save the order to CSV, update customer record, display confirmation message.
        """
        phone = self.validate_phone()
        if phone is None:
            self.confirm_label.setText("Please enter a valid phone number!")
            self.status_label.setText("Please enter a valid phone number!")
            self.phone_input.setFocus()
            return

        name = self.name_input.text().strip()
        street = self.street_input.text().strip()
        city = self.city_input.text().strip()
        zip_code = self.zip_input.text().strip()

        if not name:
            self.status_label.setText("Please enter a name!")
            self.confirm_label.setText("Please enter a name!")
            self.name_input.setFocus()
            return

        if not street:
            self.confirm_label.setText("Please enter a street address!")
            self.street_input.setFocus()
            return

        if not city:
            self.confirm_label.setText("Please enter a city!")
            self.city_input.setFocus()
            return

        if len(zip_code) != 5 or not zip_code.isdigit():
            self.confirm_label.setText("Please enter a valid zip code!")
            self.zip_input.setFocus()
            return

        contact = self.get_contact_method()
        if contact is None:
            self.confirm_label.setText("Please enter a contact method!")
            self.text_button.setFocus()
            return

        area = self.get_delivery_area()
        if area is None:
            self.confirm_label.setText("Please select a delivery area!")
            self.lincoln_button.setFocus()
            return

        instruction = self.instruction_input.toPlainText().strip()
        if self.__bottles == 0 and self.__gallons == 0:
            self.confirm_label.setText("Please select size and order quantity!")
            self.bottle_spinbox.setFocus()
            self.update_summary()
            return

        self.save_orders(phone, name, area, street, city, zip_code, contact, instruction)
        self.__orders[phone] = {
            "name": name,
            "area" : area,
            "street" : street,
            "city" : city,
            "zip" : zip_code,
            "contact" : contact
        }
        self.confirm_label.setText(f"Order received! We will contact you shortly!")

    def reset_inputs(self) -> None:
        """
        Reset quantity input back to 0
        """
        self.bottle_spinbox.setValue(0)
        self.gallon_spinbox.setValue(0)

    def clear_form(self) -> None:
        """
        Clear and reset all field back to their defaults.
        """
        self.delivery_group_box.setEnabled(True)
        for button in (self.lincoln_button, self.omaha_button, self.text_button, self.call_button):
            button.setAutoExclusive(False)
            button.setChecked(False)
            button.setAutoExclusive(True)
        self.reset_inputs()
        self.__bottles = 0
        self.__gallons = 0
        self.update_summary()
        for input_label in (self.phone_input, self.name_input, self.street_input, self.city_input, self.zip_input, self.instruction_input, self.status_label, self.confirm_label):
            input_label.clear()

        self.add_button.setText("ADD TO CART")
        self.phone_input.setFocus()

    def clear_name_reminder(self) -> None:
        """
        Clear the missing-name reminder from the status and confirmation labels once the user enter a name.
        """
        if self.name_input.text().strip():
            if "enter a name" in self.status_label.text().lower():
                self.status_label.clear()
            if "enter a name" in self.confirm_label.text().lower():
                self.confirm_label.clear()