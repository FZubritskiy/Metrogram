"""
Telegram клиент с использованием Telethon
"""
import asyncio
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from telethon.tl.types import User, Chat, Channel
from qasync import QEventLoop, asyncSlot


class TelegramClientWrapper:
    """Обертка для Telegram клиента"""
    
    def __init__(self, api_id, api_hash):
        self.api_id = api_id
        self.api_hash = api_hash
        self.client = None
        self.is_connected = False
        self.me = None
        
    async def connect(self, phone=None):
        """Подключение к Telegram"""
        try:
            self.client = TelegramClient('metrogram_session', self.api_id, self.api_hash)
            await self.client.connect()
            
            if not await self.client.is_user_authorized():
                if phone:
                    await self.client.send_code_request(phone)
                else:
                    raise Exception("Требуется авторизация")
            else:
                self.me = await self.client.get_me()
                self.is_connected = True
                return True
        except Exception as e:
            print(f"Ошибка подключения: {e}")
            return False
    
    async def sign_in(self, phone, code, password=None):
        """Вход в аккаунт"""
        try:
            await self.client.sign_in(phone, code)
            if password:
                await self.client.sign_in(password=password)
            self.me = await self.client.get_me()
            self.is_connected = True
            return True
        except SessionPasswordNeededError:
            return "password_required"
        except Exception as e:
            print(f"Ошибка входа: {e}")
            return False
    
    async def get_dialogs(self):
        """Получить список диалогов"""
        if not self.is_connected:
            return []
        
        try:
            dialogs = await self.client.get_dialogs(limit=50)
            return dialogs
        except Exception as e:
            print(f"Ошибка получения диалогов: {e}")
            return []
    
    async def get_messages(self, entity, limit=50):
        """Получить сообщения из диалога"""
        if not self.is_connected:
            return []
        
        try:
            messages = await self.client.get_messages(entity, limit=limit)
            return messages
        except Exception as e:
            print(f"Ошибка получения сообщений: {e}")
            return []
    
    async def send_message(self, entity, message):
        """Отправить сообщение"""
        if not self.is_connected:
            return False
        
        try:
            await self.client.send_message(entity, message)
            return True
        except Exception as e:
            print(f"Ошибка отправки сообщения: {e}")
            return False
    
    async def disconnect(self):
        """Отключение от Telegram"""
        if self.client:
            await self.client.disconnect()
            self.is_connected = False



