"""
Metro UI стили и компоненты для приложения
"""
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QPoint, QSize
from PyQt6.QtGui import QColor, QPalette, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QLineEdit, QTextEdit, QScrollArea,
    QFrame, QListWidget, QListWidgetItem
)


class MetroButton(QPushButton):
    """Кнопка в стиле Metro UI"""
    
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("""
            QPushButton {
                background-color: #0078D4;
                color: white;
                border: none;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: 600;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #106EBE;
            }
            QPushButton:pressed {
                background-color: #005A9E;
            }
            QPushButton:disabled {
                background-color: #CCCCCC;
                color: #666666;
            }
        """)


class MetroTextField(QLineEdit):
    """Текстовое поле в стиле Metro UI"""
    
    def __init__(self, placeholder="", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #CCCCCC;
                padding: 10px;
                font-size: 14px;
                min-height: 20px;
            }
            QLineEdit:focus {
                border: 2px solid #0078D4;
            }
        """)


class MetroTextArea(QTextEdit):
    """Многострочное текстовое поле в стиле Metro UI"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 2px solid #CCCCCC;
                padding: 10px;
                font-size: 14px;
            }
            QTextEdit:focus {
                border: 2px solid #0078D4;
            }
        """)


class MetroTile(QFrame):
    """Плитка в стиле Metro UI"""
    
    def __init__(self, title="", subtitle="", parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame {
                background-color: #0078D4;
                border: none;
                border-radius: 0px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        if title:
            title_label = QLabel(title)
            title_label.setStyleSheet("""
                QLabel {
                    color: white;
                    font-size: 20px;
                    font-weight: 600;
                }
            """)
            layout.addWidget(title_label)
        
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setStyleSheet("""
                QLabel {
                    color: rgba(255, 255, 255, 0.8);
                    font-size: 14px;
                }
            """)
            layout.addWidget(subtitle_label)
        
        self.setLayout(layout)
        self.setMinimumHeight(100)


class MetroListWidget(QListWidget):
    """Список в стиле Metro UI"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QListWidget {
                background-color: #F3F3F3;
                border: none;
                outline: none;
            }
            QListWidget::item {
                background-color: white;
                border: none;
                padding: 12px;
                margin: 2px;
                min-height: 60px;
            }
            QListWidget::item:hover {
                background-color: #E8E8E8;
            }
            QListWidget::item:selected {
                background-color: #0078D4;
                color: white;
            }
        """)


class MetroWindow(QWidget):
    """Базовое окно в стиле Metro UI"""
    
    def __init__(self, title="MetroGram", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setStyleSheet("""
            QWidget {
                background-color: #F3F3F3;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
        
        # Устанавливаем минимальный размер
        self.setMinimumSize(800, 600)



