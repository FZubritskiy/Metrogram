"""
Главное окно приложения MetroGram
"""
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QLineEdit, QTextEdit, QSplitter,
    QMessageBox, QDialog, QDialogButtonBox
)
from qasync import asyncSlot, QEventLoop
import asyncio

from metro_ui import MetroWindow, MetroButton, MetroTextField, MetroTextArea, MetroListWidget
from telegram_client import TelegramClientWrapper

# Попытка импортировать конфигурацию
try:
    from config import API_ID, API_HASH
except ImportError:
    API_ID = None
    API_HASH = None


class LoginDialog(QDialog):
    """Диалог входа в Telegram"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Вход в Telegram")
        self.setMinimumWidth(400)
        self.setStyleSheet("""
            QDialog {
                background-color: #F3F3F3;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Заголовок
        title = QLabel("MetroGram")
        title.setStyleSheet("""
            QLabel {
                font-size: 32px;
                font-weight: 300;
                color: #0078D4;
                margin-bottom: 10px;
            }
        """)
        layout.addWidget(title)
        
        # Поле для номера телефона
        self.phone_input = MetroTextField("Номер телефона")
        layout.addWidget(self.phone_input)
        
        # Поле для кода
        self.code_input = MetroTextField("Код подтверждения")
        self.code_input.setVisible(False)
        layout.addWidget(self.code_input)
        
        # Поле для пароля (2FA)
        self.password_input = MetroTextField("Пароль (2FA)")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setVisible(False)
        layout.addWidget(self.password_input)
        
        # Кнопки
        button_layout = QHBoxLayout()
        self.login_button = MetroButton("Войти")
        self.login_button.clicked.connect(self.accept)
        button_layout.addWidget(self.login_button)
        
        cancel_button = MetroButton("Отмена")
        cancel_button.clicked.connect(self.reject)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #666666;
            }
            QPushButton:hover {
                background-color: #555555;
            }
        """)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_phone(self):
        return self.phone_input.text()
    
    def get_code(self):
        return self.code_input.text()
    
    def get_password(self):
        return self.password_input.text()
    
    def show_code_input(self):
        self.code_input.setVisible(True)
        self.phone_input.setEnabled(False)
    
    def show_password_input(self):
        self.password_input.setVisible(True)
        self.code_input.setEnabled(False)


class ChatListItem(QWidget):
    """Элемент списка чатов"""
    
    clicked = pyqtSignal()
    
    def __init__(self, title, preview="", parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QWidget {
                background-color: white;
                border: none;
            }
        """)
        self.setMinimumHeight(70)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(5)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 600;
                color: #000000;
            }
        """)
        layout.addWidget(title_label)
        
        if preview:
            preview_label = QLabel(preview)
            preview_label.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    color: #666666;
                }
            """)
            preview_label.setWordWrap(True)
            layout.addWidget(preview_label)
        
        self.setLayout(layout)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class MainWindow(MetroWindow):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__("MetroGram")
        self.telegram_client = None
        self.current_dialog = None
        
        # API credentials (нужно получить на https://my.telegram.org)
        # Можно указать здесь или создать config.py на основе config_example.py
        self.api_id = API_ID
        self.api_hash = API_HASH
        
        self.init_ui()
        self.setup_event_loop()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Заголовок
        header = QWidget()
        header.setStyleSheet("""
            QWidget {
                background-color: #0078D4;
                min-height: 50px;
            }
        """)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(20, 10, 20, 10)
        
        title_label = QLabel("MetroGram")
        title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 24px;
                font-weight: 300;
            }
        """)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        self.status_label = QLabel("Не подключено")
        self.status_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.8);
                font-size: 14px;
            }
        """)
        header_layout.addWidget(self.status_label)
        
        self.login_button_header = MetroButton("Войти")
        self.login_button_header.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                padding: 8px 16px;
                font-size: 14px;
                min-height: 30px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.3);
            }
        """)
        self.login_button_header.clicked.connect(lambda: asyncio.create_task(self.login()))
        header_layout.addWidget(self.login_button_header)
        
        header.setLayout(header_layout)
        main_layout.addWidget(header)
        
        # Основной контент
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Панель чатов
        chats_panel = QWidget()
        chats_panel.setStyleSheet("""
            QWidget {
                background-color: white;
            }
        """)
        chats_panel.setMinimumWidth(300)
        chats_layout = QVBoxLayout()
        chats_layout.setContentsMargins(0, 0, 0, 0)
        chats_layout.setSpacing(0)
        
        chats_label = QLabel("Чаты")
        chats_label.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: 600;
                padding: 15px;
                background-color: #F3F3F3;
            }
        """)
        chats_layout.addWidget(chats_label)
        
        self.chats_list = MetroListWidget()
        chats_layout.addWidget(self.chats_list)
        
        chats_panel.setLayout(chats_layout)
        splitter.addWidget(chats_panel)
        
        # Панель сообщений
        messages_panel = QWidget()
        messages_panel.setStyleSheet("""
            QWidget {
                background-color: #F3F3F3;
            }
        """)
        messages_layout = QVBoxLayout()
        messages_layout.setContentsMargins(0, 0, 0, 0)
        messages_layout.setSpacing(0)
        
        self.messages_area = QTextEdit()
        self.messages_area.setReadOnly(True)
        self.messages_area.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: none;
                padding: 15px;
                font-size: 14px;
            }
        """)
        messages_layout.addWidget(self.messages_area)
        
        # Панель ввода
        input_panel = QWidget()
        input_panel.setStyleSheet("""
            QWidget {
                background-color: white;
                border-top: 1px solid #CCCCCC;
            }
        """)
        input_layout = QHBoxLayout()
        input_layout.setContentsMargins(15, 10, 15, 10)
        
        self.message_input = MetroTextArea()
        self.message_input.setMaximumHeight(100)
        input_layout.addWidget(self.message_input)
        
        self.send_button = MetroButton("Отправить")
        self.send_button.clicked.connect(self.send_message)
        self.send_button.setEnabled(False)
        input_layout.addWidget(self.send_button)
        
        input_panel.setLayout(input_layout)
        messages_layout.addWidget(input_panel)
        
        messages_panel.setLayout(messages_layout)
        splitter.addWidget(messages_panel)
        
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)
        self.setLayout(main_layout)
    
    def setup_event_loop(self):
        """Настройка асинхронного event loop"""
        try:
            loop = QEventLoop()
            asyncio.set_event_loop(loop)
        except:
            pass
    
    @asyncSlot()
    async def login(self):
        """Вход в Telegram"""
        if not self.api_id or not self.api_hash:
            QMessageBox.warning(
                self, 
                "Ошибка", 
                "Необходимо указать API ID и API Hash в файле main_window.py\n\n"
                "Получите их на https://my.telegram.org"
            )
            return
        
        dialog = LoginDialog(self)
        
        # Шаг 1: Ввод номера телефона
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        
        phone = dialog.get_phone()
        if not phone:
            QMessageBox.warning(self, "Ошибка", "Введите номер телефона")
            return
        
        self.telegram_client = TelegramClientWrapper(self.api_id, self.api_hash)
        
        # Подключение и запрос кода
        connected = await self.telegram_client.connect(phone)
        if not connected:
            QMessageBox.warning(self, "Ошибка", "Не удалось подключиться к Telegram")
            return
        
        # Шаг 2: Ввод кода
        dialog = LoginDialog(self)
        dialog.phone_input.setText(phone)
        dialog.phone_input.setEnabled(False)
        dialog.show_code_input()
        
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        
        code = dialog.get_code()
        if not code:
            QMessageBox.warning(self, "Ошибка", "Введите код подтверждения")
            return
        
        result = await self.telegram_client.sign_in(phone, code)
        
        # Шаг 3: Ввод пароля (если требуется)
        if result == "password_required":
            dialog = LoginDialog(self)
            dialog.phone_input.setText(phone)
            dialog.phone_input.setEnabled(False)
            dialog.code_input.setText(code)
            dialog.code_input.setEnabled(False)
            dialog.show_password_input()
            
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            
            password = dialog.get_password()
            if not password:
                QMessageBox.warning(self, "Ошибка", "Введите пароль")
                return
            
            result = await self.telegram_client.sign_in(phone, code, password)
        
        if self.telegram_client.is_connected:
            name = self.telegram_client.me.first_name if self.telegram_client.me else "Пользователь"
            self.status_label.setText(f"Подключено: {name}")
            self.send_button.setEnabled(True)
            self.login_button_header.setVisible(False)
            await self.load_dialogs()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось войти в аккаунт")
    
    @asyncSlot()
    async def load_dialogs(self):
        """Загрузка списка диалогов"""
        if not self.telegram_client or not self.telegram_client.is_connected:
            return
        
        self.chats_list.clear()
        dialogs = await self.telegram_client.get_dialogs()
        
        for dialog in dialogs:
            entity = dialog.entity
            title = ""
            if isinstance(entity, User):
                title = f"{entity.first_name} {entity.last_name or ''}".strip()
            elif isinstance(entity, (Chat, Channel)):
                title = entity.title
            
            if title:
                item = QListWidgetItem()
                item_widget = ChatListItem(title, dialog.message.message[:50] if dialog.message else "")
                item.setSizeHint(item_widget.sizeHint())
                self.chats_list.addItem(item)
                self.chats_list.setItemWidget(item, item_widget)
                
                # Сохраняем entity для использования при клике
                item.setData(Qt.ItemDataRole.UserRole, entity)
        
        # Подключаем обработчик клика
        self.chats_list.itemClicked.connect(self.on_chat_selected)
    
    @asyncSlot()
    async def on_chat_selected(self, item):
        """Обработка выбора чата"""
        entity = item.data(Qt.ItemDataRole.UserRole)
        if not entity:
            return
        
        self.current_dialog = entity
        await self.load_messages(entity)
    
    @asyncSlot()
    async def load_messages(self, entity):
        """Загрузка сообщений из диалога"""
        if not self.telegram_client or not self.telegram_client.is_connected:
            return
        
        self.messages_area.clear()
        messages = await self.telegram_client.get_messages(entity, limit=50)
        
        # Отображаем сообщения в обратном порядке
        for message in reversed(messages):
            sender = "Вы" if message.out else "Собеседник"
            text = message.message or "[Медиа]"
            self.messages_area.append(f"<b>{sender}:</b> {text}<br>")
    
    @asyncSlot()
    async def send_message(self):
        """Отправка сообщения"""
        if not self.telegram_client or not self.telegram_client.is_connected:
            return
        
        if not self.current_dialog:
            QMessageBox.warning(self, "Ошибка", "Выберите чат")
            return
        
        message_text = self.message_input.toPlainText().strip()
        if not message_text:
            return
        
        if await self.telegram_client.send_message(self.current_dialog, message_text):
            self.message_input.clear()
            await self.load_messages(self.current_dialog)
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось отправить сообщение")
    
    def closeEvent(self, event):
        """Обработка закрытия окна"""
        if self.telegram_client and self.telegram_client.is_connected:
            loop = asyncio.get_event_loop()
            loop.run_until_complete(self.telegram_client.disconnect())
        event.accept()

