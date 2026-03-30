from PyQt6.QtWidgets import QMainWindow, QSplitter, QColorDialog, QFileDialog
from PyQt6.QtCore import Qt, QBuffer
from PyQt6.QtGui import QFont, QColor, QPixmap, QTextBlockFormat, QTextCursor
from .canvas_widget import DocumentCanvas, CustomTextItem, CustomPixmapItem
from .sidebar import Sidebar
from core.exporter import Exporter
import json
import base64

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Генератор Сертификатов")
        self.resize(1400, 900)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        self.canvas = DocumentCanvas()
        self.sidebar = Sidebar(self)
        
        splitter.addWidget(self.sidebar)
        splitter.addWidget(self.canvas)
        splitter.setSizes([380, 1020])
        
        self.setCentralWidget(splitter)
        self.canvas.scene.selectionChanged.connect(self.on_selection_changed)

    def add_text(self):
        item = CustomTextItem("Новый текст")
        self.canvas.scene.addItem(item)
        item.setPos(self.canvas.scene.sceneRect().center())

    def add_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Выбрать фото", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            pixmap = QPixmap(file_path)
            item = CustomPixmapItem(pixmap)
            self.canvas.scene.addItem(item)
            item.setPos(self.canvas.scene.sceneRect().center())

    def add_batch_field(self):
        item = CustomTextItem("{ФИО}", is_batch=True)
        item.setDefaultTextColor(QColor("red"))
        self.canvas.scene.addItem(item)
        item.setPos(self.canvas.scene.sceneRect().center())

    def load_background(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Выбрать фон", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            pixmap = QPixmap(file_path)
            pixmap = pixmap.scaled(self.canvas.scene.sceneRect().size().toSize(), 
                                   Qt.AspectRatioMode.IgnoreAspectRatio, 
                                   Qt.TransformationMode.SmoothTransformation)
            self.canvas.set_document_background(pixmap)

    def change_orientation(self, index):
        if index == 0:
            self.canvas.scene.setSceneRect(0, 0, 1123, 794)
        else:
            self.canvas.scene.setSceneRect(0, 0, 794, 1123)
        self.canvas.scene.update()
        self.canvas.reset_view()

    # Показ нужных панелей при выделении
    def on_selection_changed(self):
        selected = self.canvas.scene.selectedItems()
        if not selected:
            self.sidebar.text_props.setVisible(False)
            self.sidebar.photo_props.setVisible(False)
            return

        item = selected[0]
        
        if isinstance(item, CustomTextItem):
            self.sidebar.text_props.setVisible(True)
            self.sidebar.photo_props.setVisible(False)
            
            font = item.font()
            self.sidebar.font_combo.blockSignals(True)
            self.sidebar.size_spin.blockSignals(True)
            self.sidebar.btn_bold.blockSignals(True)
            self.sidebar.btn_italic.blockSignals(True)
            
            self.sidebar.font_combo.setCurrentFont(font)
            self.sidebar.size_spin.setValue(font.pointSize())
            self.sidebar.btn_bold.setChecked(font.bold())
            self.sidebar.btn_italic.setChecked(font.italic())
            
            self.sidebar.font_combo.blockSignals(False)
            self.sidebar.size_spin.blockSignals(False)
            self.sidebar.btn_bold.blockSignals(False)
            self.sidebar.btn_italic.blockSignals(False)
            
        elif isinstance(item, CustomPixmapItem):
            self.sidebar.text_props.setVisible(False)
            self.sidebar.photo_props.setVisible(True)
            
            self.sidebar.slider_opacity.blockSignals(True)
            self.sidebar.slider_opacity.setValue(int(item.opacity() * 100))
            self.sidebar.slider_opacity.blockSignals(False)

    # === НАСТРОЙКИ ТЕКСТА ===
    def update_text_font(self, font):
        selected = self.canvas.scene.selectedItems()
        if selected and isinstance(selected[0], CustomTextItem):
            item = selected[0]
            current_font = item.font()
            font.setPointSize(current_font.pointSize())
            font.setBold(current_font.bold())
            font.setItalic(current_font.italic())
            item.setFont(font)

    def update_text_size(self, size):
        selected = self.canvas.scene.selectedItems()
        if selected and isinstance(selected[0], CustomTextItem):
            font = selected[0].font()
            font.setPointSize(size)
            selected[0].setFont(font)

    def update_text_style(self):
        selected = self.canvas.scene.selectedItems()
        if selected and isinstance(selected[0], CustomTextItem):
            font = selected[0].font()
            font.setBold(self.sidebar.btn_bold.isChecked())
            font.setItalic(self.sidebar.btn_italic.isChecked())
            selected[0].setFont(font)

    def change_text_color(self):
        selected = self.canvas.scene.selectedItems()
        if selected and isinstance(selected[0], CustomTextItem):
            color = QColorDialog.getColor()
            if color.isValid():
                selected[0].setDefaultTextColor(color)

    def update_text_align(self, align_flag):
        selected = self.canvas.scene.selectedItems()
        if selected and isinstance(selected[0], CustomTextItem):
            item = selected[0]
            # Задаем ширину текстового блока, чтобы выравнивание работало внутри него
            if item.textWidth() == -1:
                item.setTextWidth(item.boundingRect().width())
            
            fmt = QTextBlockFormat()
            fmt.setAlignment(align_flag)
            cursor = item.textCursor()
            cursor.select(QTextCursor.SelectionType.Document)
            cursor.mergeBlockFormat(fmt)
            item.setTextCursor(cursor)

    # === НАСТРОЙКИ ФОТО ===
    def update_photo_opacity(self, value):
        selected = self.canvas.scene.selectedItems()
        if selected and isinstance(selected[0], CustomPixmapItem):
            selected[0].setOpacity(value / 100.0)

    # === УПРАВЛЕНИЕ СЛОЯМИ ===
    def move_layer_forward(self):
        selected = self.canvas.scene.selectedItems()
        if selected:
            item = selected[0]
            # Получаем все элементы сцены
            all_items = self.canvas.scene.items()
            idx = all_items.index(item)
            # Если не верхний слой, меняем местами с предыдущим
            if idx > 0:
                item.clearFocus()
                self.canvas.scene.removeItem(item)
                # Вставляем перед предыдущим (т.е. выше по слою)
                prev_item = all_items[idx - 1]
                self.canvas.scene.addItem(item)
                item.stackBefore(prev_item)
                item.setSelected(True)

    def move_layer_backward(self):
        selected = self.canvas.scene.selectedItems()
        if selected:
            item = selected[0]
            # Получаем все элементы сцены
            all_items = self.canvas.scene.items()
            idx = all_items.index(item)
            # Если не нижний слой, меняем местами со следующим
            if idx < len(all_items) - 1:
                item.clearFocus()
                self.canvas.scene.removeItem(item)
                # Вставляем после следующего (т.е. ниже по слою)
                next_item = all_items[idx + 1]
                self.canvas.scene.addItem(item)
                item.stackBefore(next_item)
                item.setSelected(True)

    # === ШАБЛОНЫ ===
    def _pixmap_to_base64(self, pixmap: QPixmap) -> str:
        """Конвертирует QPixmap в Base64 строку"""
        if pixmap is None or pixmap.isNull():
            return ""
        try:
            buffer = QBuffer()
            buffer.open(QBuffer.OpenModeFlag.ReadWrite)
            pixmap.save(buffer, "PNG")
            data = buffer.data()
            buffer.close()
            if data.isEmpty():
                return ""
            return base64.b64encode(data).decode('utf-8')
        except Exception:
            return ""

    def _base64_to_pixmap(self, base64_str: str) -> QPixmap:
        """Конвертирует Base64 строку в QPixmap"""
        if not base64_str:
            return QPixmap()
        try:
            data = base64.b64decode(base64_str)
            pixmap = QPixmap()
            pixmap.loadFromData(data, "PNG")
            return pixmap
        except Exception as e:
            print(f"DEBUG: Ошибка загрузки pixmap: {e}")
            return QPixmap()

    def save_template(self):
        """Сохраняет текущее состояние документа в шаблон"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить шаблон", "", "Template Files (*.template);;All Files (*)"
        )
        if not file_path:
            return

        # Собираем данные о сцене
        template_data = {
            "scene_rect": [
                self.canvas.scene.sceneRect().x(),
                self.canvas.scene.sceneRect().y(),
                self.canvas.scene.sceneRect().width(),
                self.canvas.scene.sceneRect().height()
            ],
            "background": None,
            "items": []
        }

        # Сохраняем фон
        if self.canvas.doc_bg_pixmap and not self.canvas.doc_bg_pixmap.isNull():
            template_data["background"] = self._pixmap_to_base64(self.canvas.doc_bg_pixmap)

        # Сохраняем элементы (в порядке слоёв)
        items = self.canvas.scene.items()
        # items возвращает в обратном порядке (верхние слои первыми), разворачиваем
        for item in reversed(items):
            if isinstance(item, CustomTextItem):
                # Сохраняем текст
                font = item.font()
                text_data = {
                    "type": "text",
                    "text": item.toPlainText(),
                    "pos": [item.pos().x(), item.pos().y()],
                    "font_family": font.family(),
                    "font_size": font.pointSize(),
                    "font_bold": font.bold(),
                    "font_italic": font.italic(),
                    "color": item.defaultTextColor().name(),
                    "text_width": item.textWidth(),
                    "is_batch": item.is_batch
                }
                template_data["items"].append(text_data)

            elif isinstance(item, CustomPixmapItem):
                # Сохраняем изображение (используем текущий pixmap с применённой деформацией)
                current_pixmap = item.pixmap()
                if current_pixmap and not current_pixmap.isNull():
                    pixmap_data = {
                        "type": "image",
                        "pos": [item.pos().x(), item.pos().y()],
                        "pixmap": self._pixmap_to_base64(current_pixmap),
                        "opacity": item.opacity()
                    }
                    template_data["items"].append(pixmap_data)

        # Сохраняем в файл
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(template_data, f, ensure_ascii=False, indent=2)
            self.sidebar.template_info.setText(f"Шаблон сохранён:\n{file_path}\n\nЭлементов: {len(template_data['items'])}")
        except Exception as e:
            self.sidebar.template_info.setText(f"Ошибка сохранения:\n{str(e)}")

    def load_template(self):
        """Загружает шаблон из файла"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Загрузить шаблон", "", "Template Files (*.template);;All Files (*)"
        )
        if not file_path:
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                template_data = json.load(f)

            # Очищаем сцену
            self.canvas.scene.clear()

            # Восстанавливаем размер сцены
            if "scene_rect" in template_data:
                sr = template_data["scene_rect"]
                self.canvas.scene.setSceneRect(sr[0], sr[1], sr[2], sr[3])

            # Восстанавливаем фон
            if template_data.get("background"):
                bg_pixmap = self._base64_to_pixmap(template_data["background"])
                self.canvas.set_document_background(bg_pixmap)

            # Восстанавливаем элементы
            for item_data in template_data.get("items", []):
                if item_data["type"] == "text":
                    text_item = CustomTextItem(item_data["text"], item_data.get("is_batch", False))
                    text_item.setPos(item_data["pos"][0], item_data["pos"][1])
                    font = QFont(item_data["font_family"], item_data["font_size"])
                    font.setBold(item_data.get("font_bold", False))
                    font.setItalic(item_data.get("font_italic", False))
                    text_item.setFont(font)
                    text_item.setDefaultTextColor(QColor(item_data.get("color", "#000000")))
                    if item_data.get("text_width", -1) > 0:
                        text_item.setTextWidth(item_data["text_width"])
                    self.canvas.scene.addItem(text_item)

                elif item_data["type"] == "image":
                    pixmap = self._base64_to_pixmap(item_data["pixmap"])
                    image_item = CustomPixmapItem(pixmap)
                    image_item.setPos(item_data["pos"][0], item_data["pos"][1])
                    image_item.setOpacity(item_data.get("opacity", 1.0))
                    self.canvas.scene.addItem(image_item)

            info_text = f"Шаблон загружен:\n{file_path}\n\nЭлементов: {len(template_data.get('items', []))}"
            if template_data.get("background"):
                info_text += "\nФон: есть"
            self.sidebar.template_info.setText(info_text)

        except Exception as e:
            self.sidebar.template_info.setText(f"Ошибка загрузки:\n{str(e)}")

    def export_document(self):
        format_idx = self.sidebar.export_format.currentIndex()
        names = self.sidebar.batch_input.toPlainText().split('\n')
        names = [n.strip() for n in names if n.strip()]
        if not names: names = [""]
        Exporter.export(self, format_idx, names)