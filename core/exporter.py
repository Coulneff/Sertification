import os
import zipfile
from PyQt6.QtWidgets import QFileDialog
from PyQt6.QtGui import QImage, QPainter
from PyQt6.QtCore import Qt
from reportlab.pdfgen import canvas as pdf_canvas
from reportlab.lib.utils import ImageReader
import tempfile

class Exporter:
    @staticmethod
    def export(main_window, format_idx, names):
        scene = main_window.canvas.scene
        
        # Найти batch элемент
        batch_item = None
        for item in scene.items():
            if hasattr(item, 'is_batch') and item.is_batch:
                batch_item = item
                break

        save_dir = QFileDialog.getExistingDirectory(main_window, "Выберите папку для сохранения")
        if not save_dir: return

        images = []
        
        scene.clearSelection() # Снять выделение (рамки), чтобы их не было на экспорте

        # Генерация изображений в памяти
        for name in names:
            if batch_item:
                batch_item.setPlainText(name)
            
            rect = scene.sceneRect()
            image = QImage(rect.size().toSize(), QImage.Format.Format_ARGB32)
            image.fill(Qt.GlobalColor.white)
            
            painter = QPainter(image)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            scene.render(painter)
            painter.end()
            
            images.append((name if name else "Document", image))

        # Сохранение форматов
        if format_idx == 0: # PNG
            for name, img in images:
                img.save(os.path.join(save_dir, f"{name}.png"))
                
        elif format_idx == 1: # Combined PDF
            pdf_path = os.path.join(save_dir, "Combined_Document.pdf")
            rect = scene.sceneRect()
            c = pdf_canvas.Canvas(pdf_path, pagesize=(rect.width(), rect.height()))
            
            for _, img in images:
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                    img.save(tmp.name)
                    c.drawImage(ImageReader(tmp.name), 0, 0, rect.width(), rect.height())
                    c.showPage()
                os.unlink(tmp.name)
            c.save()
            
        elif format_idx == 2: # ZIP с PDF
            zip_path = os.path.join(save_dir, "Documents_Archive.zip")
            rect = scene.sceneRect()
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for name, img in images:
                    pdf_tmp_path = os.path.join(save_dir, f"{name}.pdf")
                    c = pdf_canvas.Canvas(pdf_tmp_path, pagesize=(rect.width(), rect.height()))
                    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                        img.save(tmp.name)
                        c.drawImage(ImageReader(tmp.name), 0, 0, rect.width(), rect.height())
                        c.save()
                    os.unlink(tmp.name)
                    
                    zipf.write(pdf_tmp_path, f"{name}.pdf")
                    os.unlink(pdf_tmp_path)