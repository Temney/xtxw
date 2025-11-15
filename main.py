import sys
import os

# Автоматически определяем путь к папке где лежит main.py
current_directory = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_directory)

# Если файлы в папке Scripts:
scripts_directory = os.path.join(current_directory, "Scripts")
if os.path.exists(scripts_directory):
    sys.path.append(scripts_directory)

from PyQt6.QtWidgets import QApplication
from database import Database
from auth_window import AuthWindow


def main():
    app = QApplication(sys.argv)

    db = Database()
    auth_window = AuthWindow(db)
    auth_window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()


if __name__ == '__main__':
    main()