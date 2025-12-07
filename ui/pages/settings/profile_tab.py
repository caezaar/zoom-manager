from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QLineEdit,
    QFileDialog,
    QDialog,
    QMessageBox,
)
from ui.components.modern import ModernButton, ModernLineEdit
from ui.dialogs.image_cropper import ImageCropperDialog
from .base_tab import BaseSettingsTab


class ProfileTab(BaseSettingsTab):
    def __init__(self, auth_repo, current_user_id=1):
        super().__init__()
        self.auth_repo = auth_repo
        self.current_user_id = current_user_id
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        # Old Password
        self.txt_old_pwd = ModernLineEdit(placeholder="كلمة المرور الحالية")
        self.txt_old_pwd.setEchoMode(QLineEdit.Password)
        form_layout.addRow("كلمة المرور الحالية:", self.txt_old_pwd)

        # New Password
        self.txt_new_pwd = ModernLineEdit(placeholder="كلمة المرور الجديدة")
        self.txt_new_pwd.setEchoMode(QLineEdit.Password)
        form_layout.addRow("كلمة المرور الجديدة:", self.txt_new_pwd)

        # Confirm Password
        self.txt_confirm_pwd = ModernLineEdit(placeholder="تأكيد كلمة المرور")
        self.txt_confirm_pwd.setEchoMode(QLineEdit.Password)
        form_layout.addRow("تأكيد كلمة المرور:", self.txt_confirm_pwd)

        layout.addLayout(form_layout)

        # Avatar Upload
        avatar_layout = QHBoxLayout()
        self.lbl_avatar_preview = QLabel("لا توجد صورة")
        self.lbl_avatar_preview.setFixedSize(100, 100)
        self.lbl_avatar_preview.setStyleSheet(
            "border: 1px dashed #ccc; border-radius: 50px; background: #f9f9f9; qproperty-alignment: AlignCenter;"
        )

        btn_upload_avatar = ModernButton(
            " تغيير الصورة الشخصية ", icon_name="fa5s.camera", btn_type="secondary"
        )
        btn_upload_avatar.clicked.connect(self.upload_avatar)

        avatar_layout.addWidget(QLabel("الصورة الشخصية:"))
        avatar_layout.addWidget(self.lbl_avatar_preview)
        avatar_layout.addWidget(btn_upload_avatar)
        avatar_layout.addStretch()

        layout.addLayout(avatar_layout)
        layout.addStretch()

        btn_save_profile = ModernButton(
            " حفظ التغييرات ", icon_name="fa5s.save", btn_type="success"
        )
        btn_save_profile.clicked.connect(self.save_user_profile)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_save_profile)
        layout.addLayout(btn_layout)

        self.load_profile()

    def load_profile(self):
        # Load current user avatar
        user = self.auth_repo.get_user_by_id(self.current_user_id)
        if user and user.profile_picture:
            import os
            from ui.helpers import apply_circular_avatar

            if os.path.exists(user.profile_picture):
                self.current_avatar_path = user.profile_picture
                self.lbl_avatar_preview.setText("")
                apply_circular_avatar(self.lbl_avatar_preview, user.profile_picture, 100, "#cccccc", 1)
            else:
                self.lbl_avatar_preview.setText("لا توجد صورة")
                self.lbl_avatar_preview.setStyleSheet(
                    "border: 1px dashed #ccc; border-radius: 50px; background: #f9f9f9; qproperty-alignment: AlignCenter;"
                )
        else:
            self.lbl_avatar_preview.setText("لا توجد صورة")
            self.lbl_avatar_preview.setStyleSheet(
                "border: 1px dashed #ccc; border-radius: 50px; background: #f9f9f9; qproperty-alignment: AlignCenter;"
            )

    def upload_avatar(self):
        fname, _ = QFileDialog.getOpenFileName(
            self, "اختر صورة", "", "Image files (*.jpg *.png)"
        )
        if fname:
            # Open Cropper
            cropper = ImageCropperDialog(fname, self)
            if cropper.exec_() == QDialog.Accepted and cropper.cropped_image_path:
                dest_path = cropper.cropped_image_path

                self.current_avatar_path = dest_path
                self.lbl_avatar_preview.setText("")
                from ui.helpers import apply_circular_avatar
                apply_circular_avatar(self.lbl_avatar_preview, dest_path, 100, "#cccccc", 1)

    def save_user_profile(self):
        old_pwd = self.txt_old_pwd.text()
        new_pwd = self.txt_new_pwd.text()
        confirm_pwd = self.txt_confirm_pwd.text()
        avatar = getattr(self, "current_avatar_path", None)

        # Validate Password Change
        if new_pwd:
            if not old_pwd:
                QMessageBox.warning(
                    self, "تنبيه", "يرجى إدخال كلمة المرور الحالية لتغيير كلمة المرور"
                )
                return
            if new_pwd != confirm_pwd:
                QMessageBox.warning(self, "تنبيه", "كلمة المرور الجديدة غير متطابقة")
                return

            # Verify Old Password
            if not self.auth_repo.verify_password(self.current_user_id, old_pwd):
                self.show_toast("خطأ", "كلمة المرور الحالية غير صحيحة", "ERROR")
                return

        if self.auth_repo.update_user_profile(
            self.current_user_id, new_pwd if new_pwd else None, avatar
        ):
            self.show_toast("تم", "تم تحديث الملف الشخصي بنجاح", "SUCCESS")
            self.txt_old_pwd.clear()
            self.txt_new_pwd.clear()
            self.txt_confirm_pwd.clear()
            # Notify Main Window to update avatar
            if self.window() and hasattr(self.window(), "refresh_avatar"):
                self.window().refresh_avatar()
        else:
            self.show_toast("خطأ", "فشل تحديث الملف الشخصي", "ERROR")
