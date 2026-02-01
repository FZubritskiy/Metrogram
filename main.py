"""
Главный файл приложения MetroGram
"""
import sys
import asyncio
from PyQt6.QtWidgets import QApplication
from qasync import QEventLoop

from main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    
    # Настройка асинхронного event loop
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)
    
    # Создание главного окна
    window = MainWindow()
    window.show()
    
    # Показываем диалог входа при запуске (асинхронно)
    async def show_login():
        await window.login()
    
    # Запускаем вход в фоне
    asyncio.ensure_future(show_login())
    
    # Запуск приложения
    with loop:
        sys.exit(loop.run_forever())


if __name__ == "__main__":
    main()

