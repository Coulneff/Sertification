from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsTextItem, QGraphicsPixmapItem
from PyQt6.QtCore import Qt, QRectF, QSize
from PyQt6.QtGui import QPainter, QFont, QColor, QPen, QCursor

class CustomTextItem(QGraphicsTextItem):
    def __init__(self, text="Новый текст", is_batch=False):
        super().__init__(text)
        # Разрешаем выделение и перемещение
        self.setFlags(
            QGraphicsTextItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsTextItem.GraphicsItemFlag.ItemIsMovable
        )
        # ОТКЛЮЧАЕМ взаимодействие с текстом по умолчанию (чтобы можно было перетаскивать)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        self.setFont(QFont("Arial", 24))
        self.setDefaultTextColor(QColor("black"))
        self.is_batch = is_batch
        self.resizing = False
        self.setAcceptHoverEvents(True)

    # Включаем редактирование по ДВОЙНОМУ клику
    def mouseDoubleClickEvent(self, event):
        self.setTextInteractionFlags(Qt.TextInteractionFlag.TextEditorInteraction)
        self.setFocus()
        super().mouseDoubleClickEvent(event)

    # Выключаем редактирование, если кликнули в другое место
    def focusOutEvent(self, event):
        self.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        cursor = self.textCursor()
        cursor.clearSelection()
        self.setTextCursor(cursor)
        super().focusOutEvent(event)

    def paint(self, painter, option, widget):
        if self.isSelected():
            painter.setPen(QPen(Qt.GlobalColor.gray, 1, Qt.PenStyle.DashLine))
            painter.drawRect(self.boundingRect())
            # Рисуем манипулятор (ручку) в правом нижнем углу для изменения размера
            rect = self.boundingRect()
            painter.setBrush(Qt.GlobalColor.gray)
            painter.drawRect(QRectF(rect.right() - 12, rect.bottom() - 12, 12, 12))
        super().paint(painter, option, widget)

    def hoverMoveEvent(self, event):
        rect = self.boundingRect()
        handle = QRectF(rect.right() - 12, rect.bottom() - 12, 12, 12)
        if handle.contains(event.pos()):
            self.setCursor(QCursor(Qt.CursorShape.SizeFDiagCursor))
        else:
            self.setCursor(QCursor(Qt.CursorShape.ArrowCursor))
        super().hoverMoveEvent(event)

    def mousePressEvent(self, event):
        rect = self.boundingRect()
        handle = QRectF(rect.right() - 12, rect.bottom() - 12, 12, 12)
        if handle.contains(event.pos()):
            self.resizing = True
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.resizing:
            new_width = max(50, event.pos().x())
            self.setTextWidth(new_width)
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.resizing = False
        super().mouseReleaseEvent(event)


class CustomPixmapItem(QGraphicsPixmapItem):
    def __init__(self, pixmap):
        super().__init__(pixmap)
        self.original_pixmap = pixmap  # Исходный pixmap (не изменяется)
        self.current_size = pixmap.size()  # Текущий размер
        self.setFlags(
            QGraphicsPixmapItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsPixmapItem.GraphicsItemFlag.ItemIsMovable
        )
        self.setAcceptHoverEvents(True)
        self.resizing = False

    def paint(self, painter, option, widget):
        super().paint(painter, option, widget)
        if self.isSelected():
            # Рисуем рамку
            painter.setPen(QPen(Qt.GlobalColor.blue, 2, Qt.PenStyle.DashLine))
            rect = self.boundingRect()
            painter.drawRect(rect)
            # Рисуем манипулятор (ручку) в правом нижнем углу для изменения размера
            painter.setBrush(Qt.GlobalColor.blue)
            painter.drawRect(QRectF(rect.right() - 12, rect.bottom() - 12, 12, 12))

    def hoverMoveEvent(self, event):
        rect = self.boundingRect()
        handle = QRectF(rect.right() - 12, rect.bottom() - 12, 12, 12)
        if handle.contains(event.pos()):
            self.setCursor(QCursor(Qt.CursorShape.SizeFDiagCursor))
        else:
            self.setCursor(QCursor(Qt.CursorShape.ArrowCursor))
        super().hoverMoveEvent(event)

    def mousePressEvent(self, event):
        rect = self.boundingRect()
        handle = QRectF(rect.right() - 12, rect.bottom() - 12, 12, 12)
        if handle.contains(event.pos()):
            self.resizing = True # Начинаем изменение размера
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.resizing:
            new_w = max(20, event.pos().x())
            new_h = max(20, event.pos().y())
            self.current_size = QSize(int(new_w), int(new_h))
            # Всегда масштабируем от оригинального pixmap
            scaled_pix = self.original_pixmap.scaled(
                self.current_size,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.setPixmap(scaled_pix)
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.resizing = False
        super().mouseReleaseEvent(event)


class DocumentCanvas(QGraphicsView):
    def __init__(self):
        super().__init__()
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        
        self.scene.setSceneRect(0, 0, 1123, 794)
        
        self._is_panning = False
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.zoom_factor = 1.0
        self.doc_bg_pixmap = None

    def set_document_background(self, pixmap):
        self.doc_bg_pixmap = pixmap
        self.scene.update()

    def drawBackground(self, painter, rect):
        painter.fillRect(rect, QColor("#E0E0E0"))
        page_rect = self.sceneRect()
        if self.doc_bg_pixmap:
            painter.drawPixmap(page_rect.toRect(), self.doc_bg_pixmap)
        else:
            painter.fillRect(page_rect, Qt.GlobalColor.white)
        painter.setPen(QPen(QColor("#999999"), 2))
        painter.drawRect(page_rect)

    def wheelEvent(self, event):
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            zoom_in = 1.1
            zoom_out = 1 / zoom_in
            self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
            factor = zoom_in if event.angleDelta().y() > 0 else zoom_out
            self.scale(factor, factor)
        else:
            super().wheelEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Space:
            self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
            self._is_panning = True
        elif event.key() == Qt.Key.Key_Delete:
            for item in self.scene.selectedItems():
                self.scene.removeItem(item)
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        if event.key() == Qt.Key.Key_Space and not event.isAutoRepeat():
            self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
            self._is_panning = False
        super().keyReleaseEvent(event)

    def reset_view(self):
        self.fitInView(self.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)