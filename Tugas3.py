#Nama : Amalia Mirasafitri
#NIM : F1D02310002
#Kelas : C 

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QTableWidget, QTableWidgetItem,
    QToolBar, QComboBox, QLineEdit, QMessageBox,
    QDialog, QFormLayout, QVBoxLayout, QPushButton,
    QLabel, QDateEdit, QStatusBar, QWidget, QHBoxLayout
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor

class BadgeItem(QTableWidgetItem):
    def __init__(self, text, color):
        super().__init__(text)
        self.setTextAlignment(Qt.AlignCenter)
        self.setForeground(Qt.white)
        self.setBackground(QColor(color))

class TaskDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Task")

        layout = QFormLayout()

        self.title = QLineEdit()
        self.priority = QComboBox()
        self.priority.addItems(["High", "Medium", "Low"])

        self.status = QComboBox()
        self.status.addItems(["Todo", "In Progress", "Done"])

        self.date = QDateEdit()
        self.date.setCalendarPopup(True)
        self.date.setDate(QDate.currentDate())

        layout.addRow("Judul:", self.title)
        layout.addRow("Prioritas:", self.priority)
        layout.addRow("Status:", self.status)
        layout.addRow("Due:", self.date)

        btn = QPushButton("Save")
        btn.clicked.connect(self.accept)

        main = QVBoxLayout()
        main.addLayout(layout)
        main.addWidget(btn)
        self.setLayout(main)

        if data:
            self.title.setText(data[0])
            self.priority.setCurrentText(data[1])
            self.status.setCurrentText(data[2])
            self.date.setDate(QDate.fromString(data[3], "yyyy-MM-dd"))

    def get(self):
        return (
            self.title.text(),
            self.priority.currentText(),
            self.status.currentText(),
            self.date.date().toString("yyyy-MM-dd")
        )

class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Task Manager")
        self.resize(950, 500)

        self.tasks = []

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["No", "Judul Task", "Prioritas", "Status", "Due Date"])
        self.setCentralWidget(self.table)

        # Toolbar custom
        toolbar = QToolBar()
        self.addToolBar(toolbar)

        self.btn_add = QPushButton("+ Add Task")
        self.btn_add.setObjectName("addBtn")
        self.btn_add.clicked.connect(self.add)

        self.btn_edit = QPushButton("✏ Edit")
        self.btn_edit.setObjectName("editBtn")
        self.btn_edit.clicked.connect(self.edit)

        self.btn_delete = QPushButton("🗑 Delete")
        self.btn_delete.setObjectName("deleteBtn")
        self.btn_delete.clicked.connect(self.delete)

        self.filter = QComboBox()
        self.filter.addItems(["Semua", "High", "Medium", "Low", "Todo", "In Progress", "Done"])
        self.filter.currentTextChanged.connect(self.apply_filter)

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Cari task...")
        self.search.textChanged.connect(self.apply_filter)

        container = QWidget()
        layout = QHBoxLayout()
        layout.addWidget(self.btn_add)
        layout.addWidget(self.btn_edit)
        layout.addWidget(self.btn_delete)
        layout.addWidget(QLabel("Filter:"))
        layout.addWidget(self.filter)
        layout.addWidget(self.search)
        layout.setSpacing(10)
        container.setLayout(layout)

        toolbar.addWidget(container)

        self.status = QStatusBar()
        self.setStatusBar(self.status)

        self.style()

    def add(self):
        d = TaskDialog(self)
        if d.exec():
            self.tasks.append(d.get())
            self.load()

    def edit(self):
        r = self.table.currentRow()
        if r < 0: return
        d = TaskDialog(self, self.tasks[r])
        if d.exec():
            self.tasks[r] = d.get()
            self.load()

    def delete(self):
        r = self.table.currentRow()
        if r < 0: return
        if QMessageBox.question(self, "Konfirmasi", "Hapus task?") == QMessageBox.Yes:
            self.tasks.pop(r)
            self.load()

    def load(self):
        self.table.setRowCount(0)

        for i, t in enumerate(self.tasks):
            self.table.insertRow(i)

            self.table.setItem(i, 0, QTableWidgetItem(str(i+1)))
            self.table.setItem(i, 1, QTableWidgetItem(t[0]))

            # Badge warna
            color_map = {
                "High": "#e74c3c",
                "Medium": "#f39c12",
                "Low": "#27ae60"
            }
            self.table.setItem(i, 2, BadgeItem(t[1], color_map[t[1]]))

            status_text = t[2]
            if status_text == "Done":
                status_text += " ✓"
            self.table.setItem(i, 3, QTableWidgetItem(status_text))

            self.table.setItem(i, 4, QTableWidgetItem(t[3]))

        self.update_status()

    def apply_filter(self):
        key = self.search.text().lower()
        flt = self.filter.currentText()

        for i in range(self.table.rowCount()):
            title = self.table.item(i, 1).text().lower()
            pr = self.table.item(i, 2).text()
            st = self.table.item(i, 3).text()

            show = key in title and (flt == "Semua" or flt in (pr, st))
            self.table.setRowHidden(i, not show)

    def update_status(self):
        total = len(self.tasks)
        done = sum(1 for t in self.tasks if t[2] == "Done")
        progress = sum(1 for t in self.tasks if t[2] == "In Progress")
        todo = sum(1 for t in self.tasks if t[2] == "Todo")

        self.status.showMessage(f"Total: {total} tasks | Done: {done} | In Progress: {progress} | Todo: {todo}")

    def style(self):
        self.setStyleSheet("""
        QMainWindow { background: #ecf0f1; }

        QToolBar { background: #bdc3c7; padding: 8px; }

        QPushButton#addBtn {
            background: #27ae60; color: white; border-radius: 6px; padding: 6px 12px;
        }
        QPushButton#editBtn {
            background: #3498db; color: white; border-radius: 6px; padding: 6px 12px;
        }
        QPushButton#deleteBtn {
            background: #e74c3c; color: white; border-radius: 6px; padding: 6px 12px;
        }

        QTableWidget {
            background: white;
            border-radius: 10px;
            gridline-color: #dcdde1;
        }

        QHeaderView::section {
            background: #34495e;
            color: white;
            padding: 8px;
        }

        QLineEdit, QComboBox {
            padding: 5px;
            border-radius: 6px;
            border: 1px solid #ccc;
            background: white;
        }
        """)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = Main()
    w.show()
    sys.exit(app.exec())
