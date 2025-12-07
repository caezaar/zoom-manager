from PyQt5.QtWidgets import QGraphicsObject, QGraphicsItem
from PyQt5.QtCore import Qt, QRectF, QPointF, QSizeF, pyqtSignal
from PyQt5.QtGui import QPen, QColor


class CropRectItem(QGraphicsObject):
    """
    A custom graphics item that represents a resizable, movable crop rectangle.
    Features:
    - 8 resizing handles (corners + sides)
    - Grid overlay (Rule of Thirds)
    - Aspect ratio locking
    """

    rectChanged = pyqtSignal(QRectF)

    def __init__(self, rect=QRectF(0, 0, 100, 100), parent=None):
        super().__init__(parent)
        self._rect = rect
        self._aspect_ratio = None  # None = Free
        self.setFlag(QGraphicsItem.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)

        self.handle_size = 10
        self.handles = {}
        self.current_handle = None
        self.mouse_press_pos = None
        self.mouse_press_rect = None

        # Colors
        self.border_color = QColor(255, 255, 255)
        self.grid_color = QColor(255, 255, 255, 100)
        self.handle_color = QColor(255, 255, 255)

        self.update_handles()

    def boundingRect(self):
        # Add padding for handles
        padding = self.handle_size + 10  # Extra padding to avoid artifacts
        return self._rect.adjusted(-padding, -padding, padding, padding)

    def paint(self, painter, option, widget):
        self.paint_manual(painter)

    def paint_manual(self, painter):
        # Draw Border
        pen = QPen(self.border_color, 1.5)
        pen.setCosmetic(True)  # Width stays same regardless of zoom
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(self._rect)

        # Draw Grid (Rule of Thirds)
        self.draw_grid(painter)

        # Draw Handles
        painter.setBrush(self.handle_color)
        painter.setPen(Qt.NoPen)
        for handle_rect in self.handles.values():
            painter.drawRect(handle_rect)

    def draw_grid(self, painter):
        pen = QPen(self.grid_color, 1, Qt.DashLine)
        pen.setCosmetic(True)
        painter.setPen(pen)

        w = self._rect.width()
        h = self._rect.height()

        # Vertical Lines
        painter.drawLine(
            QPointF(self._rect.left() + w / 3, self._rect.top()),
            QPointF(self._rect.left() + w / 3, self._rect.bottom()),
        )
        painter.drawLine(
            QPointF(self._rect.left() + 2 * w / 3, self._rect.top()),
            QPointF(self._rect.left() + 2 * w / 3, self._rect.bottom()),
        )

        # Horizontal Lines
        painter.drawLine(
            QPointF(self._rect.left(), self._rect.top() + h / 3),
            QPointF(self._rect.right(), self._rect.top() + h / 3),
        )
        painter.drawLine(
            QPointF(self._rect.left(), self._rect.top() + 2 * h / 3),
            QPointF(self._rect.right(), self._rect.top() + 2 * h / 3),
        )

    def update_handles(self):
        r = self._rect
        s = self.handle_size
        hs = s / 2

        self.handles = {
            "tl": QRectF(r.left() - hs, r.top() - hs, s, s),  # Top-Left
            "tr": QRectF(r.right() - hs, r.top() - hs, s, s),  # Top-Right
            "bl": QRectF(r.left() - hs, r.bottom() - hs, s, s),  # Bottom-Left
            "br": QRectF(r.right() - hs, r.bottom() - hs, s, s),  # Bottom-Right
            "t": QRectF(r.center().x() - hs, r.top() - hs, s, s),  # Top
            "b": QRectF(r.center().x() - hs, r.bottom() - hs, s, s),  # Bottom
            "l": QRectF(r.left() - hs, r.center().y() - hs, s, s),  # Left
            "r": QRectF(r.right() - hs, r.center().y() - hs, s, s),  # Right
        }

    def hoverMoveEvent(self, event):
        pos = event.pos()
        handle = self.get_handle_at(pos)

        if handle in ["tl", "br"]:
            self.setCursor(Qt.SizeFDiagCursor)
        elif handle in ["tr", "bl"]:
            self.setCursor(Qt.SizeBDiagCursor)
        elif handle in ["t", "b"]:
            self.setCursor(Qt.SizeVerCursor)
        elif handle in ["l", "r"]:
            self.setCursor(Qt.SizeHorCursor)
        elif self._rect.contains(pos):
            self.setCursor(Qt.SizeAllCursor)
        else:
            self.setCursor(Qt.ArrowCursor)

        super().hoverMoveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.mouse_press_pos = event.pos()
            self.mouse_press_rect = QRectF(self._rect)
            self.current_handle = self.get_handle_at(event.pos())

            if self.current_handle:
                # If resizing, don't move the item itself
                self.setFlag(QGraphicsItem.ItemIsMovable, False)
            else:
                # If inside rect but not handle, move
                if self._rect.contains(event.pos()):
                    self.setFlag(QGraphicsItem.ItemIsMovable, True)
                else:
                    event.ignore()
                    return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.current_handle:
            self.resize_rect(event.pos())
        else:
            super().mouseMoveEvent(event)
            # Ensure we stay within bounds?
            # Ideally the parent view/scene should constrain, or we constrain here.
            # For now, let's just emit changed.
            self.rectChanged.emit(self.sceneBoundingRect())

    def mouseReleaseEvent(self, event):
        self.current_handle = None
        self.setFlag(QGraphicsItem.ItemIsMovable, True)
        self.update_handles()
        self.rectChanged.emit(self.sceneBoundingRect())
        super().mouseReleaseEvent(event)

    def get_handle_at(self, pos):
        for name, rect in self.handles.items():
            if rect.contains(pos):
                return name
        return None

    def resize_rect(self, pos):
        r = QRectF(self.mouse_press_rect)
        dx = pos.x() - self.mouse_press_pos.x()
        dy = pos.y() - self.mouse_press_pos.y()

        # Aspect Ratio Handling
        if self._aspect_ratio:
            # If aspect ratio is locked, we need to constrain dx/dy
            # Simple approach: Use width change to drive height change or vice versa
            pass

        if self.current_handle == "tl":
            r.setTopLeft(r.topLeft() + QPointF(dx, dy))
        elif self.current_handle == "tr":
            r.setTopRight(r.topRight() + QPointF(dx, dy))
        elif self.current_handle == "bl":
            r.setBottomLeft(r.bottomLeft() + QPointF(dx, dy))
        elif self.current_handle == "br":
            r.setBottomRight(r.bottomRight() + QPointF(dx, dy))
        elif self.current_handle == "t":
            r.setTop(r.top() + dy)
        elif self.current_handle == "b":
            r.setBottom(r.bottom() + dy)
        elif self.current_handle == "l":
            r.setLeft(r.left() + dx)
        elif self.current_handle == "r":
            r.setRight(r.right() + dx)

        # Normalize (handle negative width/height)
        r = r.normalized()

        # Minimum Size
        if r.width() < 20 or r.height() < 20:
            return

        self.prepareGeometryChange()
        self._rect = r
        self.update_handles()
        self.update()
        self.rectChanged.emit(self.sceneBoundingRect())

    def set_aspect_ratio(self, ratio):
        self.prepareGeometryChange()
        self._aspect_ratio = ratio
        if ratio:
            # Adjust current rect to match ratio
            c = self._rect.center()
            w = self._rect.width()
            h = w / ratio
            self._rect = QRectF(c.x() - w / 2, c.y() - h / 2, w, h)
            self.update_handles()
        self.update()
        self.rectChanged.emit(self.sceneBoundingRect())

    def start_creation(self, pos):
        """
        Start creating a new crop box from the given position.
        """
        self.prepareGeometryChange()
        self._rect = QRectF(pos, QSizeF(0, 0))
        self.update_handles()
        self.mouse_press_pos = pos
        self.mouse_press_rect = self._rect
        self.current_handle = "br"  # Simulate dragging bottom-right
        self.setFlag(QGraphicsItem.ItemIsMovable, False)
        self.update()
        self.rectChanged.emit(self.sceneBoundingRect())

    @property
    def rect(self):
        return self._rect
