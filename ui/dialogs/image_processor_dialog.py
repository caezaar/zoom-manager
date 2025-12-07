from PyQt5.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QFileDialog,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QProgressDialog,
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon, QPixmap
import os
import tempfile
from .image_cropper import ImageCropperDialog

from .modern_dialog import ModernDialog


class ImageProcessorDialog(ModernDialog):
    def __init__(
        self,
        parent=None,
        client_name="",
        phone="",
        order_id=None,
        file_transfer_service=None,
        target_ip="",
    ):
        super().__init__("معالجة وإرسال الصور", parent, width=800, height=600)

        self.client_name = client_name
        self.phone = phone
        self.order_id = order_id
        self.file_transfer_service = file_transfer_service
        self.target_ip = target_ip
        self.image_paths = []

        self.init_ui()

    def init_ui(self):
        # 1. Header (Client Info)
        header_layout = QHBoxLayout()

        self.container_name, self.txt_name = self.create_input(
            "اسم العميل", "fa5s.user"
        )
        self.txt_name.setText(self.client_name)

        self.container_phone, self.txt_phone = self.create_input(
            "رقم الهاتف", "fa5s.phone"
        )
        self.txt_phone.setText(self.phone)

        header_layout.addWidget(self.container_name)
        header_layout.addWidget(self.container_phone)

        self.body_layout.addLayout(header_layout)

        # 2. Image Selection Area
        action_layout = QHBoxLayout()

        btn_add = self.create_action_button("إضافة صور", "fa5s.images")
        btn_add.clicked.connect(self.browse_images)

        btn_clear = self.create_action_button("مسح الكل", "fa5s.trash")
        btn_clear.clicked.connect(self.clear_images)

        self.btn_crop = self.create_action_button("قص الصورة المحددة", "fa5s.crop")
        self.btn_crop.clicked.connect(self.open_cropper)
        self.btn_crop.setEnabled(False)

        action_layout.addWidget(btn_add)
        action_layout.addWidget(self.btn_crop)
        action_layout.addWidget(btn_clear)
        action_layout.addStretch()

        self.body_layout.addLayout(action_layout)

        # 3. Image List (Thumbnails)
        self.list_widget = QListWidget()
        self.list_widget.setIconSize(QSize(100, 100))
        self.list_widget.setViewMode(QListWidget.IconMode)
        self.list_widget.setResizeMode(QListWidget.Adjust)
        self.list_widget.setSpacing(10)
        self.list_widget.itemClicked.connect(self.on_item_clicked)
        self.body_layout.addWidget(self.list_widget)

        # 4. Footer Actions
        self.add_footer_buttons("إرسال للمصمم", self.process_and_send)

    def browse_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "اختر الصور", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if files:
            for f in files:
                self.add_image_to_list(f)

    def add_image_to_list(self, path):
        if path in self.image_paths:
            return

        self.image_paths.append(path)

        # Create Thumbnail
        pixmap = QPixmap(path).scaled(
            100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        item = QListWidgetItem(QIcon(pixmap), os.path.basename(path))
        item.setToolTip(path)
        self.list_widget.addItem(item)

    def clear_images(self):
        self.image_paths = []
        self.list_widget.clear()
        self.btn_crop.setEnabled(False)

    def on_item_clicked(self, item):
        self.btn_crop.setEnabled(True)

    def open_cropper(self):
        current_item = self.list_widget.currentItem()
        if not current_item:
            return

        # Find path from tooltip
        path = current_item.toolTip()
        if not os.path.exists(path):
            return

        # Create temp path for output
        temp_dir = os.path.join(tempfile.gettempdir(), "ZNotify_Crops")
        os.makedirs(temp_dir, exist_ok=True)
        output_path = os.path.join(temp_dir, f"crop_{os.urandom(4).hex()}.jpg")

        cropper = ImageCropperDialog(
            path, self, crop_shape="rectangle", output_path=output_path
        )
        if cropper.exec_() == QDialog.Accepted:
            new_path = cropper.cropped_image_path
            if new_path and os.path.exists(new_path):
                # Update list
                row = self.list_widget.row(current_item)

                # Update path in list
                self.image_paths[row] = new_path

                # Update Item
                pixmap = QPixmap(new_path).scaled(
                    100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation
                )
                current_item.setIcon(QIcon(pixmap))
                current_item.setToolTip(new_path)

    def process_and_send(self):
        if not self.image_paths:
            QMessageBox.warning(self, "تنبيه", "الرجاء اختيار صور أولاً.")
            return

        phone = self.txt_phone.text().strip()
        # Phone is optional for transfer? No, receiver needs it to open WhatsApp.
        if not phone:
            QMessageBox.warning(self, "تنبيه", "الرجاء إدخال رقم الهاتف.")
            return

        if not self.file_transfer_service or not self.target_ip:
            QMessageBox.critical(
                self, "خطأ", "خدمة النقل غير متوفرة أو عنوان المصمم غير معروف."
            )
            return

        # Prepare Metadata
        metadata = {
            "client_name": self.txt_name.text(),
            "phone": phone,
            "order_id": self.order_id,
        }

        # Show Progress (Simple)
        progress = QProgressDialog("جاري إرسال الملفات...", "إلغاء", 0, 0, self)
        progress.setWindowModality(Qt.WindowModal)
        progress.show()

        # Send
        # Note: This is blocking in current implementation.
        # Ideally should be threaded, but for MVP blocking is acceptable if files aren't huge.
        # Since we implemented streaming, it might take time.
        # But running in main thread will freeze UI.
        # TODO: Move to thread if needed.

        try:
            success = self.file_transfer_service.send_files(
                self.target_ip, self.image_paths, metadata
            )
            progress.close()

            if success:
                QMessageBox.information(self, "نجاح", "تم إرسال الملفات للمصمم بنجاح.")
                self.accept()
            else:
                QMessageBox.critical(
                    self, "خطأ", "فشل إرسال الملفات. تأكد من اتصال المصمم."
                )
        except Exception as e:
            progress.close()
            QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء الإرسال: {str(e)}")
