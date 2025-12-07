from PyQt5.QtWidgets import (
    QHBoxLayout,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsPixmapItem,
    QSlider,
    QLabel,
    QComboBox,
    QInputDialog,
)
from PyQt5.QtCore import Qt, QRectF
from PyQt5.QtGui import (
    QPixmap,
    QPainter,
    QColor,
    QPainterPath,
    QTransform,
)
import os
import datetime
from .modern_dialog import ModernDialog
from ..components.crop_rect_item import CropRectItem
from services.crop_preset_repository import CropPresetRepository


class OverlayGraphicsView(QGraphicsView):
    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self.overlay_color = QColor(0, 0, 0, 180)
        self.crop_item = None
        self.dialog = parent  # Reference to dialog for logic
        self.setViewportUpdateMode(QGraphicsView.FullViewportUpdate)

    def set_crop_item(self, item):
        self.crop_item = item
        self.crop_item.rectChanged.connect(self.viewport().update)

    def drawForeground(self, painter, rect):
        if not self.crop_item:
            return

        # 1. Draw Overlay in VIEW coordinates
        # We use View coordinates to ensure the overlay covers the entire viewport
        # regardless of zoom/pan.

        view_width = self.viewport().width()
        view_height = self.viewport().height()

        # Calculate the "hole" in View coordinates
        # We use the TIGHT rect (excluding handles) to ensure the overlay
        # goes exactly up to the border of the crop box.
        # Since CropRectItem is at 0,0, its rect is in scene coords.
        tight_rect_scene = self.crop_item.rect
        poly = self.mapFromScene(tight_rect_scene)
        tight_rect_view = poly.boundingRect()

        # Create path
        path = QPainterPath()
        path.addRect(0, 0, view_width, view_height)
        crop_path = QPainterPath()
        crop_path.addRect(
            tight_rect_view.x(),
            tight_rect_view.y(),
            tight_rect_view.width(),
            tight_rect_view.height(),
        )
        path = path.subtracted(crop_path)

        painter.save()
        painter.resetTransform()  # Switch to View Coords
        painter.setBrush(self.overlay_color)
        painter.setPen(Qt.NoPen)
        painter.drawPath(path)
        painter.restore()  # Switch back to Scene Coords

        # 2. Draw Crop UI (Border, Handles, Grid) in SCENE coordinates
        # We draw this manually on top of the overlay so it's always visible/bright.
        self.crop_item.paint_manual(painter)

    def mousePressEvent(self, event):
        # Handle "Draw to Create"
        if self.crop_item:
            # Check if click is inside crop item or handles
            spos = self.mapToScene(event.pos())

            # If we are clicking handles, let item handle it
            if self.crop_item.get_handle_at(spos):
                super().mousePressEvent(event)
                return

            # If inside rect, let item handle move
            if self.crop_item.sceneBoundingRect().contains(spos):
                super().mousePressEvent(event)
                return

            # If outside, start new creation
            self.crop_item.start_creation(spos)

            # Forward event to item to start dragging immediately
            # We need to manually trigger the item's mouse press logic
            # But since we just reset the rect to 0,0 at pos, the item is now under mouse?
            # Yes, start_creation sets rect at pos.
            # We need to simulate a press on the item's 'br' handle.

            # Actually, simpler: Just let the user drag.
            # The item is now at pos with size 0.
            # We need to pass the event to the item so it captures the mouse.

            # Re-map event to item local coords?
            # Item is at 0,0 (it's a QGraphicsObject in scene).

            # Let's just call super, which will propagate to scene -> item.
            # But we need to ensure item accepts it.
            super().mousePressEvent(event)
        else:
            super().mousePressEvent(event)


class ImageCropperDialog(ModernDialog):
    def __init__(
        self, image_path, parent=None, crop_shape="rectangle", output_path=None
    ):
        super().__init__("قص وتعديل الصورة", parent, width=900, height=700)
        self.image_path = image_path
        self.crop_shape = crop_shape
        self.custom_output_path = output_path
        self.cropped_image_path = None
        self.rotation_angle = 0
        self.repo = CropPresetRepository()

        self.init_ui()
        # Disable shadow for this dialog as it conflicts with QPainter in QGraphicsView
        self.container.setGraphicsEffect(None)

    def init_ui(self):
        # Graphics View for Cropping
        self.scene = QGraphicsScene()
        self.view = OverlayGraphicsView(self.scene, self)
        self.view.setRenderHint(QPainter.Antialiasing)
        self.view.setDragMode(QGraphicsView.NoDrag)  # We handle drag in item
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.view.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.view.setStyleSheet("background: #333; border: none; border-radius: 8px;")

        # Load Image
        self.original_pixmap = QPixmap(self.image_path)
        self.pixmap = self.original_pixmap
        self.item = QGraphicsPixmapItem(self.pixmap)
        self.scene.addItem(self.item)

        # Crop Item
        # Initial size: 80% of image
        img_rect = self.item.boundingRect()
        w = img_rect.width() * 0.8
        h = img_rect.height() * 0.8
        cx = img_rect.width() / 2
        cy = img_rect.height() / 2

        self.crop_item = CropRectItem(QRectF(cx - w / 2, cy - h / 2, w, h))
        self.crop_item.setOpacity(
            0
        )  # Hide the actual item, we draw it manually in drawForeground
        self.scene.addItem(self.crop_item)
        self.view.set_crop_item(self.crop_item)

        self.body_layout.addWidget(self.view)

        # Controls Toolbar
        controls_layout = QHBoxLayout()

        # Aspect Ratio
        lbl_ratio = QLabel("الأبعاد:")
        self.combo_ratio = QComboBox()
        self.load_presets()
        self.combo_ratio.currentIndexChanged.connect(self.change_aspect_ratio)

        btn_add_preset = self.create_action_button("", "fa5s.plus")
        btn_add_preset.setToolTip("حفظ الأبعاد الحالية")
        btn_add_preset.clicked.connect(self.save_preset)

        # Rotation
        btn_rotate_l = self.create_action_button("", "fa5s.undo")
        btn_rotate_l.setToolTip("تدوير يسار")
        btn_rotate_l.clicked.connect(lambda: self.rotate_image(-90))

        btn_rotate_r = self.create_action_button("", "fa5s.redo")
        btn_rotate_r.setToolTip("تدوير يمين")
        btn_rotate_r.clicked.connect(lambda: self.rotate_image(90))

        # Zoom
        lbl_zoom = QLabel("  تغيير العرض:")
        self.slider_zoom = QSlider(Qt.Horizontal)
        self.slider_zoom.setMinimum(10)
        self.slider_zoom.setMaximum(200)
        self.slider_zoom.setValue(100)
        self.slider_zoom.valueChanged.connect(self.zoom_view)

        controls_layout.addWidget(lbl_ratio)
        controls_layout.addWidget(self.combo_ratio)
        controls_layout.addWidget(btn_add_preset)
        controls_layout.addSpacing(20)
        controls_layout.addWidget(btn_rotate_l)
        controls_layout.addWidget(btn_rotate_r)
        controls_layout.addSpacing(20)
        controls_layout.addWidget(lbl_zoom)
        controls_layout.addWidget(self.slider_zoom)
        controls_layout.addStretch()

        self.body_layout.addLayout(controls_layout)

        # Footer Buttons
        self.add_footer_buttons("حفظ", self.crop_and_save)

    def load_presets(self):
        self.combo_ratio.clear()
        self.combo_ratio.addItem("حر", None)

        presets = self.repo.get_all()
        for p in presets:
            self.combo_ratio.addItem(p["name"], p["ratio"])

    def save_preset(self):
        name, ok = QInputDialog.getText(self, "حفظ الأبعاد", "اسم الإعداد المسبق:")
        if ok and name:
            # Calculate current ratio
            r = self.crop_item.rect
            if r.height() > 0:
                ratio = r.width() / r.height()
                self.repo.add_preset(name, ratio)
                self.load_presets()
                # Select the new preset
                index = self.combo_ratio.findText(name)
                if index >= 0:
                    self.combo_ratio.setCurrentIndex(index)

    def showEvent(self, event):
        super().showEvent(event)
        self.fit_view()

    def fit_view(self):
        self.view.fitInView(self.item, Qt.KeepAspectRatio)
        self.base_matrix = self.view.transform()

    def zoom_view(self, value):
        # Scale the VIEW
        scale_factor = value / 100.0
        self.view.setTransform(self.base_matrix)
        self.view.scale(scale_factor, scale_factor)

    def change_aspect_ratio(self, index):
        ratio = self.combo_ratio.currentData()
        self.crop_item.set_aspect_ratio(ratio)

    def rotate_image(self, angle):
        self.rotation_angle = (self.rotation_angle + angle) % 360

        transform = QTransform().rotate(self.rotation_angle)
        self.pixmap = self.original_pixmap.transformed(
            transform, Qt.SmoothTransformation
        )
        self.item.setPixmap(self.pixmap)

        # Reset crop item to center
        img_rect = self.item.boundingRect()
        self.scene.setSceneRect(img_rect)

        w = img_rect.width() * 0.8
        h = img_rect.height() * 0.8
        cx = img_rect.width() / 2
        cy = img_rect.height() / 2

        # We need to reset the crop item logic or just update its rect
        # Ideally, we should keep the relative crop if possible, but resetting is safer for now
        self.crop_item._rect = QRectF(cx - w / 2, cy - h / 2, w, h)
        self.crop_item.update_handles()
        self.crop_item.update()

        self.fit_view()

    def crop_and_save(self):
        # 1. Get Crop Rect in Scene Coords
        crop_rect = self.crop_item.sceneBoundingRect()

        # 2. Intersect with Image Rect to avoid empty areas
        img_rect = self.item.sceneBoundingRect()
        final_rect = crop_rect.intersected(img_rect)

        # 3. Render
        cropped_pixmap = self.pixmap.copy(final_rect.toRect())

        # Save
        if self.custom_output_path:
            self.cropped_image_path = self.custom_output_path
            os.makedirs(os.path.dirname(self.custom_output_path), exist_ok=True)
        else:
            dest_dir = "assets/temp"
            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir)
            file_name = (
                f"cropped_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.png"
            )
            self.cropped_image_path = os.path.join(dest_dir, file_name)

        cropped_pixmap.save(self.cropped_image_path)
        self.accept()
