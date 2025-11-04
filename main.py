import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget, 
                             QLabel, QTableView, QPushButton, QHBoxLayout,
                             QToolBar, QMessageBox, QFileDialog)
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtSql import QSqlDatabase, QSqlTableModel, QSqlQuery
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import Qt
from ui.equipment_dialog import EquipmentDialog
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Учет компьютерной техники")
        self.setGeometry(100, 100, 1024, 768)

        self.setStyleSheet("background-color: #FFFFFF;")

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
    
        header = QLabel("Система учета компьютерной техники")
        header.setStyleSheet("background-color: #D52B1E; color: #FFFFFF; font-size: 24px; padding: 10px;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)

        add_action = QAction(QIcon("icons/add.png"), "Добавить", self)
        add_action.triggered.connect(self.add_equipment)
        toolbar.addAction(add_action)

        edit_action = QAction(QIcon("icons/edit.png"), "Редактировать", self)
        edit_action.triggered.connect(self.edit_equipment)
        toolbar.addAction(edit_action)

        delete_action = QAction(QIcon("icons/delete.png"), "Удалить", self)
        delete_action.triggered.connect(self.delete_equipment)
        toolbar.addAction(delete_action)

        pdf_action = QAction(QIcon("icons/pdf.png"), "Экспорт в PDF", self)
        pdf_action.triggered.connect(self.export_to_pdf)
        toolbar.addAction(pdf_action)

        print_action = QAction(QIcon("icons/print.png"), "Печать", self)
        print_action.triggered.connect(self.print_table)
        toolbar.addAction(print_action)

        spacer = QWidget()
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        layout.addWidget(content_area)

        self.db = QSqlDatabase.addDatabase("QSQLITE")
        self.db.setDatabaseName("database/equipment.db")

        if not self.db.open():
            print("Error: Could not open database")
            return

        self.model = QSqlTableModel(self, self.db)
        self.model.setTable("equipment")
        self.model.setHeaderData(0, Qt.Orientation.Horizontal, "ID")
        self.model.setHeaderData(1, Qt.Orientation.Horizontal, "Наименование")
        self.model.setHeaderData(2, Qt.Orientation.Horizontal, "Инвентарный номер")
        self.model.setHeaderData(3, Qt.Orientation.Horizontal, "Серийный номер")
        self.model.setHeaderData(4, Qt.Orientation.Horizontal, "Дата приобретения")
        self.model.setHeaderData(5, Qt.Orientation.Horizontal, "Статус")
        self.model.select()

        self.table_view = QTableView()
        self.table_view.setModel(self.model)
        content_layout.addWidget(self.table_view)

        button_layout = QHBoxLayout()
        content_layout.addLayout(button_layout)

        add_button = QPushButton("Добавить")
        add_button.clicked.connect(self.add_equipment)
        button_layout.addWidget(add_button)

        edit_button = QPushButton("Редактировать")
        edit_button.clicked.connect(self.edit_equipment)
        button_layout.addWidget(edit_button)

        delete_button = QPushButton("Удалить")
        delete_button.clicked.connect(self.delete_equipment)
        button_layout.addWidget(delete_button)

        footer = QLabel("© 2025")
        footer.setStyleSheet("background-color: #0039A6; color: #FFFFFF; padding: 5px;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)

    def add_equipment(self):
        dialog = EquipmentDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            query = QSqlQuery()
            query.prepare("""
                INSERT INTO equipment (name, inventory_number, serial_number, purchase_date, status)
                VALUES (:name, :inventory_number, :serial_number, :purchase_date, :status)
            """)
            query.bindValue(":name", data["name"])
            query.bindValue(":inventory_number", data["inventory_number"])
            query.bindValue(":serial_number", data["serial_number"])
            query.bindValue(":purchase_date", data["purchase_date"])
            query.bindValue(":status", data["status"])
            if query.exec():
                self.model.select()
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось добавить оборудование.")

    def edit_equipment(self):
        row = self.table_view.currentIndex().row()
        if row < 0:
            return

        record = self.model.record(row)
        dialog = EquipmentDialog(self)
        dialog.set_data({
            "name": record.value("name"),
            "inventory_number": record.value("inventory_number"),
            "serial_number": record.value("serial_number"),
            "purchase_date": record.value("purchase_date"),
            "status": record.value("status")
        })

        if dialog.exec():
            data = dialog.get_data()
            record.setValue("name", data["name"])
            record.setValue("inventory_number", data["inventory_number"])
            record.setValue("serial_number", data["serial_number"])
            record.setValue("purchase_date", data["purchase_date"])
            record.setValue("status", data["status"])
            if self.model.setRecord(row, record):
                self.model.select()
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось обновить оборудование.")

    def delete_equipment(self):
        row = self.table_view.currentIndex().row()
        if row < 0:
            return

        reply = QMessageBox.question(self, "Подтверждение", "Вы уверены, что хотите удалить эту запись?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            if self.model.removeRow(row):
                self.model.select()
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось удалить оборудование.")

    def export_to_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить PDF", "", "PDF Files (*.pdf)")
        if not path:
            return

        doc = SimpleDocTemplate(path, pagesize=letter)
        elements = []
        
        pdfmetrics.registerFont(TTFont('DejaVuSans', 'C:/Windows/Fonts/arial.ttf'))


        styles = getSampleStyleSheet()
        style = styles["Normal"]
        style.fontName = 'DejaVuSans'

        title = Paragraph("Отчет по оборудованию", style)
        elements.append(title)

        data = []
        header = [self.model.headerData(i, Qt.Orientation.Horizontal) for i in range(self.model.columnCount())]
        data.append(header)

        for row in range(self.model.rowCount()):
            data.append([self.model.data(self.model.index(row, col)) for col in range(self.model.columnCount())])

        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'DejaVuSans'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        elements.append(table)
        doc.build(elements)
        QMessageBox.information(self, "Успех", f"Данные экспортированы в {path}")

    def print_table(self):
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        dialog = QPrintDialog(printer, self)

        if dialog.exec() == QPrintDialog.DialogCode.Accepted:
            painter = QPainter()
            painter.begin(printer)

            page_rect = printer.pageRect(QPrinter.Unit.DevicePixel)
            
            title_font = QFont("Arial", 20, QFont.Weight.Bold)
            painter.setFont(title_font)
            
            title_rect = QRect(0, 0, page_rect.width(), 100)
            painter.drawText(title_rect, Qt.AlignmentFlag.AlignCenter, "Отчет по оборудованию")

            table_font = QFont("Arial", 10)
            painter.setFont(table_font)

            rows = self.model.rowCount()
            cols = self.model.columnCount()

            cell_padding = 10
            column_widths = [0] * cols
            for c in range(cols):
                header_text = self.model.headerData(c, Qt.Orientation.Horizontal)
                header_width = painter.fontMetrics().horizontalAdvance(header_text) + 2 * cell_padding
                column_widths[c] = header_width

                for r in range(rows):
                    cell_text = str(self.model.data(self.model.index(r, c)))
                    cell_width = painter.fontMetrics().horizontalAdvance(cell_text) + 2 * cell_padding
                    if cell_width > column_widths[c]:
                        column_widths[c] = cell_width

            total_width = sum(column_widths)
            if total_width > page_rect.width():
                scale_factor = page_rect.width() / total_width
                column_widths = [int(w * scale_factor) for w in column_widths]
                total_width = sum(column_widths)

            x_start = (page_rect.width() - total_width) // 2
            y_start = title_rect.bottom() + 20
            row_height = painter.fontMetrics().height() + 2 * cell_padding

            x = x_start
            for c in range(cols):
                header_rect = QRect(x, y_start, column_widths[c], row_height)
                painter.drawRect(header_rect)
                painter.drawText(header_rect, Qt.AlignmentFlag.AlignCenter, self.model.headerData(c, Qt.Orientation.Horizontal))
                x += column_widths[c]

            y = y_start + row_height
            for r in range(rows):
                x = x_start
                for c in range(cols):
                    cell_rect = QRect(x, y, column_widths[c], row_height)
                    painter.drawRect(cell_rect)
                    painter.drawText(cell_rect, Qt.AlignmentFlag.AlignCenter, str(self.model.data(self.model.index(r, c))))
                    x += column_widths[c]
                y += row_height

            painter.end()
            QMessageBox.information(self, "Успех", "Данные отправлены на печать.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())