from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QPushButton, 
                             QLabel, QComboBox, QTextEdit, QGroupBox, QFontComboBox, QSpinBox, QSlider)
from PyQt6.QtCore import Qt

class Sidebar(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setFixedWidth(380)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()

        self.init_tools_tab()
        self.init_document_tab()
        self.init_templates_tab()
        self.init_help_tab()

        layout.addWidget(self.tabs)
        
        export_layout = QVBoxLayout()
        self.export_format = QComboBox()
        self.export_format.addItems(["PNG (Картинки)", "PDF (Общий файл)", "PDF (Архив + ZIP)"])
        btn_export = QPushButton("💾 Скачать (Экспорт)")
        btn_export.clicked.connect(self.main_window.export_document)
        export_layout.addWidget(self.export_format)
        export_layout.addWidget(btn_export)
        layout.addLayout(export_layout)

    def init_tools_tab(self):
        tab = QWidget()
        l = QVBoxLayout(tab)
        
        btn_text = QPushButton("+ Текст")
        btn_text.clicked.connect(self.main_window.add_text)
        
        btn_photo = QPushButton("+ Фото")
        btn_photo.clicked.connect(self.main_window.add_photo)
        
        btn_batch = QPushButton("+ Список ФИО (Пакетно)")
        btn_batch.clicked.connect(self.main_window.add_batch_field)
        
        l.addWidget(btn_text)
        l.addWidget(btn_photo)
        l.addWidget(btn_batch)

        # === ПАНЕЛЬ СВОЙСТВ ТЕКСТА ===
        self.text_props = QGroupBox("Свойства выделенного текста")
        tp_layout = QVBoxLayout(self.text_props)
        
        h1 = QHBoxLayout()
        self.font_combo = QFontComboBox()
        self.font_combo.currentFontChanged.connect(self.main_window.update_text_font)
        self.size_spin = QSpinBox()
        self.size_spin.setRange(8, 200)
        self.size_spin.setValue(24)
        self.size_spin.valueChanged.connect(self.main_window.update_text_size)
        h1.addWidget(self.font_combo)
        h1.addWidget(self.size_spin)
        
        h2 = QHBoxLayout()
        self.btn_bold = QPushButton("Ж")
        self.btn_bold.setCheckable(True)
        self.btn_bold.clicked.connect(self.main_window.update_text_style)
        
        self.btn_italic = QPushButton("К")
        self.btn_italic.setCheckable(True)
        self.btn_italic.clicked.connect(self.main_window.update_text_style)
        
        self.btn_color = QPushButton("Цвет")
        self.btn_color.clicked.connect(self.main_window.change_text_color)
        h2.addWidget(self.btn_bold)
        h2.addWidget(self.btn_italic)
        h2.addWidget(self.btn_color)

        h3 = QHBoxLayout()
        self.btn_align_left = QPushButton("Лево")
        self.btn_align_center = QPushButton("Центр")
        self.btn_align_right = QPushButton("Право")
        self.btn_align_left.clicked.connect(lambda: self.main_window.update_text_align(Qt.AlignmentFlag.AlignLeft))
        self.btn_align_center.clicked.connect(lambda: self.main_window.update_text_align(Qt.AlignmentFlag.AlignCenter))
        self.btn_align_right.clicked.connect(lambda: self.main_window.update_text_align(Qt.AlignmentFlag.AlignRight))
        h3.addWidget(self.btn_align_left)
        h3.addWidget(self.btn_align_center)
        h3.addWidget(self.btn_align_right)

        h4 = QHBoxLayout()
        self.btn_layer_up = QPushButton("↑ Вперёд")
        self.btn_layer_down = QPushButton("↓ Назад")
        self.btn_layer_up.clicked.connect(self.main_window.move_layer_forward)
        self.btn_layer_down.clicked.connect(self.main_window.move_layer_backward)
        h4.addWidget(self.btn_layer_up)
        h4.addWidget(self.btn_layer_down)

        tp_layout.addLayout(h1)
        tp_layout.addLayout(h2)
        tp_layout.addLayout(h3)
        tp_layout.addLayout(h4)

        # === ПАНЕЛЬ СВОЙСТВ ФОТО ===
        self.photo_props = QGroupBox("Свойства выделенного фото")
        pp_layout = QVBoxLayout(self.photo_props)
        self.slider_opacity = QSlider(Qt.Orientation.Horizontal)
        self.slider_opacity.setRange(10, 100)
        self.slider_opacity.setValue(100)
        self.slider_opacity.valueChanged.connect(self.main_window.update_photo_opacity)
        pp_layout.addWidget(QLabel("Прозрачность:"))
        pp_layout.addWidget(self.slider_opacity)

        h5 = QHBoxLayout()
        self.btn_photo_layer_up = QPushButton("↑ Вперёд")
        self.btn_photo_layer_down = QPushButton("↓ Назад")
        self.btn_photo_layer_up.clicked.connect(self.main_window.move_layer_forward)
        self.btn_photo_layer_down.clicked.connect(self.main_window.move_layer_backward)
        h5.addWidget(self.btn_photo_layer_up)
        h5.addWidget(self.btn_photo_layer_down)
        pp_layout.addLayout(h5)

        # Скрываем панели, пока ничего не выделено
        self.text_props.setVisible(False)
        self.photo_props.setVisible(False)

        l.addWidget(self.text_props)
        l.addWidget(self.photo_props)

        self.batch_input = QTextEdit()
        self.batch_input.setPlaceholderText("Иванов Иван\nПетров Петр")
        l.addWidget(QLabel("Список для пакетной генерации:"))
        l.addWidget(self.batch_input)
        self.tabs.addTab(tab, "Инструменты")

    def init_document_tab(self):
        tab = QWidget()
        l = QVBoxLayout(tab)

        self.combo_orientation = QComboBox()
        self.combo_orientation.addItems(["А4 Альбомная (1123x794)", "А4 Книжная (794x1123)"])
        self.combo_orientation.currentIndexChanged.connect(self.main_window.change_orientation)

        btn_bg = QPushButton("Загрузить фон")
        btn_bg.clicked.connect(self.main_window.load_background)

        btn_reset = QPushButton("⟲ Сбросить вид")
        btn_reset.clicked.connect(lambda: self.main_window.canvas.reset_view())

        l.addWidget(QLabel("Ориентация листа:"))
        l.addWidget(self.combo_orientation)
        l.addWidget(btn_bg)
        l.addWidget(btn_reset)
        l.addStretch()
        self.tabs.addTab(tab, "Документ")

    def init_templates_tab(self):
        tab = QWidget()
        l = QVBoxLayout(tab)

        btn_save_template = QPushButton("💾 Сохранить шаблон")
        btn_save_template.clicked.connect(self.main_window.save_template)

        btn_load_template = QPushButton("📂 Загрузить шаблон")
        btn_load_template.clicked.connect(self.main_window.load_template)

        self.template_info = QTextEdit()
        self.template_info.setReadOnly(True)
        self.template_info.setPlaceholderText("Здесь будет информация о загруженном шаблоне...")
        self.template_info.setMaximumHeight(150)

        l.addWidget(QLabel("Управление шаблонами документов"))
        l.addStretch()
        l.addWidget(btn_save_template)
        l.addWidget(btn_load_template)
        l.addStretch()
        l.addWidget(QLabel("Информация о шаблоне:"))
        l.addWidget(self.template_info)
        l.addStretch()

        self.tabs.addTab(tab, "Шаблоны")

    def init_help_tab(self):
        tab = QWidget()
        l = QVBoxLayout(tab)
        help_text = QTextEdit()
        help_text.setReadOnly(True)
        help_text.setHtml("<h3>Инструкция</h3><p>• <b>Двойной клик</b> по тексту — редактировать.<br>• <b>Перетаскивание за угол</b> фото — изменить размер/деформировать.<br>• Ctrl+Колесо мыши — масштаб.</p>")
        l.addWidget(help_text)
        self.tabs.addTab(tab, "Помощь")