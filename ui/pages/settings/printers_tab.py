from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QComboBox,
    QLabel,
    QCheckBox,
)
from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen, QFont
from PyQt5.QtCore import Qt
from PyQt5.QtPrintSupport import QPrinterInfo
from ui.components.modern import ModernButton
from .base_tab import BaseSettingsTab


class PrintersTab(BaseSettingsTab):
    def __init__(self, storage_service):
        super().__init__()
        self.storage = storage_service
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Form Layout
        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        # 1. Default Printer
        self.combo_printers = QComboBox()
        self.combo_printers.setStyleSheet(
            "padding: 8px; border: 1px solid #ccc; border-radius: 4px;"
        )

        # Populate Printers
        printers = QPrinterInfo.availablePrinters()
        printer_names = [p.printerName() for p in printers]
        if not printer_names:
            printer_names = ["No Printers Found"]
        self.combo_printers.addItems(printer_names)

        form_layout.addRow("الطابعة الافتراضية:", self.combo_printers)

        # 2. Paper Size
        self.combo_paper = QComboBox()
        self.combo_paper.addItems(["A4", "A5", "Thermal 80mm"])
        self.combo_paper.setStyleSheet(
            "padding: 8px; border: 1px solid #ccc; border-radius: 4px;"
        )
        self.combo_paper.currentTextChanged.connect(self.update_preview)
        form_layout.addRow("مقاس الورق:", self.combo_paper)

        layout.addLayout(form_layout)

        # --- Preview Area ---
        preview_group = self.create_group("معاينة الشكل (Preview)")
        l_prev = preview_group.layout()

        self.lbl_preview = QLabel()
        self.lbl_preview.setAlignment(Qt.AlignCenter)
        self.lbl_preview.setStyleSheet(
            "background-color: #e0e0e0; border: 1px solid #999; border-radius: 4px;"
        )
        self.lbl_preview.setMinimumHeight(250)
        l_prev.addWidget(self.lbl_preview)

        layout.addWidget(preview_group)
        # --------------------

        # 3. Auto Print
        self.chk_auto_print = QCheckBox("طباعة الفاتورة تلقائياً عند الحفظ")
        self.chk_auto_print.setStyleSheet("font-size: 14px; margin-top: 10px;")
        layout.addWidget(self.chk_auto_print)

        layout.addStretch()

        # Save Button
        btn_save = ModernButton(
            " حفظ إعدادات الطابعة ", icon_name="fa5s.save", btn_type="success"
        )
        btn_save.clicked.connect(self.save_printer_settings)
        btn_save.setCursor(Qt.PointingHandCursor)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

        # Initial Preview
        self.update_preview(self.combo_paper.currentText())
        self.load_printer_settings()

    def update_preview(self, paper_size):
        """Draws a mock layout based on paper size."""
        try:
            # Canvas Size
            w, h = 300, 220
            pixmap = QPixmap(w, h)
            pixmap.fill(Qt.transparent)  # Transparent background for the widget

            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.Antialiasing)

            # Default to A4 if empty
            if not paper_size:
                paper_size = "A4"

            # Draw Paper Sheet
            if "Thermal" in paper_size:
                # Long Narrow Strip
                paper_w, paper_h = 80, 200
                x = (w - paper_w) // 2
                y = 10

                # Shadow/Border
                painter.setBrush(QColor("#ddd"))
                painter.setPen(Qt.NoPen)
                painter.drawRect(x + 2, y + 2, paper_w, paper_h)

                # Paper
                painter.setBrush(QColor("white"))
                painter.setPen(QPen(QColor("#999"), 1))
                painter.drawRect(x, y, paper_w, paper_h)

                # Content Mockup (Thermal)
                painter.setPen(QColor("#333"))
                painter.setFont(QFont("Arial", 8, QFont.Bold))
                painter.drawText(x, y + 20, paper_w, 15, Qt.AlignCenter, "STUDIO")

                painter.setPen(QColor("#666"))
                painter.drawLine(x + 10, y + 30, x + paper_w - 10, y + 30)

                # Items
                painter.setFont(QFont("Arial", 6))
                for i in range(5):
                    dy = y + 40 + (i * 15)
                    painter.drawText(x + 5, dy, "Item " + str(i + 1))
                    painter.drawText(x + paper_w - 25, dy, "$10")

                # Total
                painter.drawLine(x + 10, y + 130, x + paper_w - 10, y + 130)
                painter.setFont(QFont("Arial", 7, QFont.Bold))
                painter.drawText(x, y + 145, paper_w, 15, Qt.AlignCenter, "Total: $50")

                # Barcode
                painter.setBrush(QColor("black"))
                painter.drawRect(x + 15, y + 170, paper_w - 30, 20)

            else:
                # A4 / A5 (Standard Page)
                if paper_size == "A4":
                    paper_w, paper_h = 140, 200  # Aspect Ratio ~1.4
                else:
                    paper_w, paper_h = 160, 110  # A5 Landscape-ish

                x = (w - paper_w) // 2
                y = 10

                # Shadow/Border
                painter.setBrush(QColor("#ddd"))
                painter.setPen(Qt.NoPen)
                painter.drawRect(x + 2, y + 2, paper_w, paper_h)

                # Paper
                painter.setBrush(QColor("white"))
                painter.setPen(QPen(QColor("#999"), 1))
                painter.drawRect(x, y, paper_w, paper_h)

                # Content Mockup (A4)
                # Header
                painter.setBrush(QColor("#f0f0f0"))
                painter.setPen(Qt.NoPen)
                painter.drawRect(x + 5, y + 5, paper_w - 10, 30)

                painter.setPen(QColor("#333"))
                painter.setFont(QFont("Arial", 8, QFont.Bold))
                painter.drawText(x + 10, y + 25, "INVOICE")

                # Table
                painter.setBrush(Qt.NoBrush)
                painter.setPen(QColor("#ccc"))
                painter.drawRect(x + 5, y + 45, paper_w - 10, 100)
                painter.drawLine(x + 5, y + 60, x + paper_w - 5, y + 60)  # Header Line

                # Rows
                for i in range(4):
                    dy = y + 60 + (i * 20)
                    painter.drawLine(x + 5, dy, x + paper_w - 5, dy)

                # Footer
                painter.setPen(QColor("#333"))
                painter.setFont(QFont("Arial", 7, QFont.Bold))
                painter.drawText(
                    x + 5, y + 160, paper_w - 10, 15, Qt.AlignRight, "Total: $500"
                )

            painter.end()
            self.lbl_preview.setPixmap(pixmap)

        except Exception as e:
            print(f"Preview Error: {e}")

    def load_printer_settings(self):
        try:
            data = self.storage.load_custom_data("Settings", "printers.json", quiet=True) or {}

            # Set Printer
            default_printer = data.get("default_printer", "")
            if default_printer:
                index = self.combo_printers.findText(default_printer)
                if index >= 0:
                    self.combo_printers.setCurrentIndex(index)

            # Set Paper
            paper_size = data.get("paper_size", "A4")
            index = self.combo_paper.findText(paper_size)
            if index >= 0:
                self.combo_paper.setCurrentIndex(index)

            # Set Auto Print
            auto_print = data.get("auto_print", "False") == "True"
            self.chk_auto_print.setChecked(auto_print)

        except Exception as e:
            print(f"Error loading printer settings: {e}")

    def save_printer_settings(self):
        try:
            settings = {
                "default_printer": self.combo_printers.currentText(),
                "paper_size": self.combo_paper.currentText(),
                "auto_print": str(self.chk_auto_print.isChecked()),
            }

            if self.storage.save_custom_data("Settings", "printers.json", settings):
                self.show_toast("تم", "تم حفظ إعدادات الطابعة بنجاح", "SUCCESS")
            else:
                self.show_toast("خطأ", "فشل الحفظ", "ERROR")

        except Exception as e:
            self.show_toast("خطأ", f"فشل الحفظ: {str(e)}", "ERROR")
