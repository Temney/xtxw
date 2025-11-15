from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QMessageBox, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class AuthWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('ПК Клуб - Авторизация')
        self.setFixedSize(400, 500)
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #2c3e50, stop: 1 #34495e);
                color: white;
            }
            QLineEdit {
                background-color: white;
                border: 2px solid #3498db;
                border-radius: 15px;
                padding: 15px 12px;
                font-size: 14px;
                font-family: Arial;
                color: black;
            }
            QLineEdit:focus {
                border: 2px solid #2980b9;
            }
            QPushButton {
                background-color: #3498db;
                border: none;
                border-radius: 15px;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                font-family: Arial;
                color: white;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QPushButton#register {
                background-color: transparent;
                border: 2px solid #3498db;
            }
            QPushButton#register:hover {
                background-color: rgba(52, 152, 219, 0.2);
            }
            QPushButton#showPassword {
                background-color: transparent;
                border: 2px solid #3498db;
                padding: 8px;
                border-radius: 10px;
                max-width: 40px;
            }
        """)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        # Заголовок
        title = QLabel('ПК КЛУБ')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont('Arial', 36, QFont.Weight.Bold))
        title.setStyleSheet("color: #3498db; margin-bottom: 30px;")

        # Форма авторизации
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

        # Поле логина
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText('Логин')

        # Поле пароля с кнопкой показа
        password_layout = QHBoxLayout()
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Пароль')
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.show_password_btn = QPushButton('👁')
        self.show_password_btn.setObjectName('showPassword')
        self.show_password_btn.setCheckable(True)
        self.show_password_btn.clicked.connect(self.toggle_password_visibility)

        password_layout.addWidget(self.password_input)
        password_layout.addWidget(self.show_password_btn)

        # Кнопки
        self.login_btn = QPushButton('Войти')
        self.login_btn.clicked.connect(self.login)

        self.register_btn = QPushButton('Регистрация')
        self.register_btn.setObjectName('register')
        self.register_btn.clicked.connect(self.open_register)

        form_layout.addWidget(self.login_input)
        form_layout.addLayout(password_layout)
        form_layout.addWidget(self.login_btn)
        form_layout.addWidget(self.register_btn)

        form_frame.setLayout(form_layout)

        layout.addWidget(title)
        layout.addWidget(form_frame)

        self.setLayout(layout)

    def toggle_password_visibility(self):
        if self.show_password_btn.isChecked():
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.show_password_btn.setText('🔒')
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.show_password_btn.setText('👁')

    def login(self):
        login = self.login_input.text()
        password = self.password_input.text()

        if not login or not password:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля')
            return

        user = self.db.authenticate_user(login, password)
        if user:
            self.hide()  # Скрываем окно авторизации вместо закрытия

            if user['type'] == 'client':
                from client_window import ClientWindow
                self.client_window = ClientWindow(self.db, user)
                self.client_window.show()
            else:
                from admin_window import AdminWindow
                self.admin_window = AdminWindow(self.db, user)
                self.admin_window.show()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Неверный логин или пароль')


    def open_register(self):
        from register_window import RegisterWindow
        self.register_window = RegisterWindow(self.db, self)  # Передаем self для возврата
        self.register_window.show()
        self.hide()  # Скрываем окно авторизации