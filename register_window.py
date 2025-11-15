from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QMessageBox, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class RegisterWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('ПК Клуб - Регистрация')
        self.setFixedSize(400, 600)
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #2c3e50, stop: 1 #34495e);
                color: white;
            }
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.1);
                border: 2px solid rgba(255, 255, 255, 0.2);
                border-radius: 15px;
                font-size: 14px;
                color: white;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
            QPushButton {
                background-color: #3498db;
                border: none;
                border-radius: 15px;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        # Заголовок
        title = QLabel('РЕГИСТРАЦИЯ')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont('Arial', 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #3498db; margin-bottom: 30px;")

        # Форма регистрации
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.05);
                border-radius: 20px;
                padding: 30px;
            }
        """)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Поля ввода
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText('Имя')

        self.surname_input = QLineEdit()
        self.surname_input.setPlaceholderText('Фамилия')

        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText('Логин')

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Пароль')
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText('Подтвердите пароль')
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)

        # Кнопки
        self.register_btn = QPushButton('Зарегистрироваться')
        self.register_btn.clicked.connect(self.register)

        self.back_btn = QPushButton('Назад')
        self.back_btn.clicked.connect(self.go_back)

        form_layout.addWidget(self.name_input)
        form_layout.addWidget(self.surname_input)
        form_layout.addWidget(self.login_input)
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(self.confirm_password_input)
        form_layout.addWidget(self.register_btn)
        form_layout.addWidget(self.back_btn)

        form_frame.setLayout(form_layout)

        layout.addWidget(title)
        layout.addWidget(form_frame)

        self.setLayout(layout)

    def register(self):
        name = self.name_input.text()
        surname = self.surname_input.text()
        login = self.login_input.text()
        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()

        if not all([name, surname, login, password, confirm_password]):
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля')
            return

        if password != confirm_password:
            QMessageBox.warning(self, 'Ошибка', 'Пароли не совпадают')
            return

        if len(password) < 4:
            QMessageBox.warning(self, 'Ошибка', 'Пароль должен содержать минимум 4 символа')
            return

        if self.db.register_client(name, surname, login, password):
            QMessageBox.information(self, 'Успех', 'Регистрация прошла успешно!')
            self.close()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Логин уже занят')

    def go_back(self):
        from auth_window import AuthWindow
        self.auth_window = AuthWindow(self.db)
        self.auth_window.show()
        self.close()