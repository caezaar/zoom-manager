from PyQt5.QtGui import QPixmap, QPainter, QPainterPath, QColor, QBrush
from PyQt5.QtCore import Qt, QSize
import qtawesome as qta
from .styles import COLORS

def apply_circular_avatar(label, image_path, size, border_color=None, border_width=2):
    """
    Applies a circular mask to an image and sets it to the given label.
    If image_path is None or invalid, sets a default icon.
    
    Args:
        label (QLabel): The label to set the pixmap on.
        image_path (str): Path to the image file.
        size (int): Diameter of the circle (width and height).
        border_color (str): Hex color code for the border. Defaults to COLORS['primary'].
        border_width (int): Width of the border.
    """
    if border_color is None:
        border_color = COLORS['primary']

    # Create a transparent pixmap for drawing
    target = QPixmap(size, size)
    target.fill(Qt.transparent)

    painter = QPainter(target)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setRenderHint(QPainter.SmoothPixmapTransform)

    # Load and scale source image
    source = QPixmap()
    if image_path and isinstance(image_path, str):
        source = QPixmap(image_path)
    
    if not source.isNull():
        # Scale image to cover the target size (aspect ratio preserved)
        scaled = source.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        
        # Calculate crop rect to center the image
        x = (scaled.width() - size) // 2
        y = (scaled.height() - size) // 2
        
        # Create circular path
        path = QPainterPath()
        path.addEllipse(0, 0, size, size)
        
        painter.setClipPath(path)
        painter.drawPixmap(0, 0, scaled, x, y, size, size)
    else:
        # Draw default icon background
        painter.setBrush(QBrush(QColor("white")))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(0, 0, size, size)
        
        # Draw default icon
        icon = qta.icon("fa5s.user", color=COLORS["text_light"])
        icon_size = int(size * 0.6)
        icon_pixmap = icon.pixmap(icon_size, icon_size)
        
        x = (size - icon_size) // 2
        y = (size - icon_size) // 2
        painter.drawPixmap(x, y, icon_pixmap)

    # Draw Border
    painter.setClipping(False)
    pen = painter.pen()
    pen.setColor(QColor(border_color))
    pen.setWidth(border_width)
    painter.setPen(pen)
    painter.setBrush(Qt.NoBrush)
    
    # Adjust for border width to avoid clipping
    painter.drawEllipse(border_width // 2, border_width // 2, size - border_width, size - border_width)

    painter.end()

    label.setPixmap(target)
    label.setFixedSize(size, size)
    # Clear any conflicting stylesheets
    label.setStyleSheet("background: transparent; border: none;")
