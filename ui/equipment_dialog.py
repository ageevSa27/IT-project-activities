from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, 
                             QLineEdit, QPushButton, QDateEdit, QComboBox)
from PyQt6.QtCore import QDate

class EquipmentDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить/Редактировать оборудование")

        layout = QVBoxLayout(self)
        form_layout = QFormLayout()

        self.name_edit = QLineEdit()
        self.inventory_number_edit = QLineEdit()
        self.serial_number_edit = QLineEdit()
        self.purchase_date_edit = QDateEdit(QDate.currentDate())
        self.purchase_date_edit.setCalendarPopup(True)
        self.status_combo = QComboBox()
        self.status_combo.addItems(["В эксплуатации", "На складе", "В ремонте", "Списано"])

        form_layout.addRow("Наименование:", self.name_edit)
        form_layout.addRow("Инвентарный номер:", self.inventory_number_edit)
        form_layout.addRow("Серийный номер:", self.serial_number_edit)
        form_layout.addRow("Дата приобретения:", self.purchase_date_edit)
        form_layout.addRow("Статус:", self.status_combo)

        layout.addLayout(form_layout)

        self.ok_button = QPushButton("OK")
        self.cancel_button = QPushButton("Отмена")

        button_layout = QVBoxLayout()
        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)

        layout.addLayout(button_layout)

        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

    def get_data(self):
        return {
            "name": self.name_edit.text(),
            "inventory_number": self.inventory_number_edit.text(),
            "serial_number": self.serial_number_edit.text(),
            "purchase_date": self.purchase_date_edit.date().toString("yyyy-MM-dd"),
            "status": self.status_combo.currentText()
        }

    def set_data(self, data):
        self.name_edit.setText(data.get("name", ""))
        self.inventory_number_edit.setText(data.get("inventory_number", ""))
        self.serial_number_edit.setText(data.get("serial_number", ""))
        date = QDate.fromString(data.get("purchase_date", ""), "yyyy-MM-dd")
        if date.isValid():
            self.purchase_date_edit.setDate(date)
        self.status_combo.setCurrentText(data.get("status", ""))