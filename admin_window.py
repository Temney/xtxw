from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QMessageBox, QFrame, QTabWidget, QHeaderView,
                             QComboBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor


class AdminWindow(QWidget):
    def __init__(self, db, user_data):
        super().__init__()
        self.db = db
        self.user_data = user_data
        self.init_ui()
        self.load_data()

    def init_ui(self):
        self.setWindowTitle(f'ПК Клуб - Администратор ({self.user_data["name"]} {self.user_data["surname"]})')
        self.setMinimumSize(1200, 800)
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #2c3e50, stop: 1 #34495e);
                color: white;
            }
            QTabWidget::pane {
                border: 2px solid #e74c3c;
                border-radius: 10px;
                background-color: rgba(255, 255, 255, 0.05);
            }
            QTabBar::tab {
                background-color: #34495e;
                color: white;
                padding: 10px 20px;
                border: 1px solid #e74c3c;
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QTabBar::tab:selected {
                background-color: #e74c3c;
            }
            QTableWidget {
                background-color: rgba(255, 255, 255, 0.05);
                border: 1px solid #e74c3c;
                border-radius: 10px;
                gridline-color: #e74c3c;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #e74c3c;
            }
            QHeaderView::section {
                background-color: #e74c3c;
                color: white;
                padding: 10px;
                border: none;
            }
            QPushButton {
                background-color: #e74c3c;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
                font-size: 14px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:pressed {
                background-color: #a93226;
            }
            QComboBox {
                background-color: rgba(255, 255, 255, 0.1);
                border: 2px solid #e74c3c;
                border-radius: 10px;
                padding: 8px;
                color: white;
                min-width: 150px;
            }
        """)

        # Кнопка выхода в правом верхнем углу
        exit_btn = QPushButton('Выйти')
        exit_btn.setFixedSize(80, 40)
        exit_btn.clicked.connect(self.exit_to_auth)

        # Создаем layout для заголовка с кнопкой выхода
        header_layout = QHBoxLayout()
        title = QLabel(f'Панель администратора - {self.user_data["name"]} {self.user_data["surname"]}')
        title.setFont(QFont('Arial', 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #e74c3c;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(exit_btn)

        # Вкладки
        self.tabs = QTabWidget()

        # Вкладка компьютеров
        self.computers_tab = QWidget()
        self.init_computers_tab()

        # Вкладка сеансов
        self.sessions_tab = QWidget()
        self.init_sessions_tab()

        self.tabs.addTab(self.computers_tab, "Управление компьютерами")
        self.tabs.addTab(self.sessions_tab, "История сеансов")

        # Основной layout
        main_layout = QVBoxLayout()
        main_layout.addLayout(header_layout)
        main_layout.addWidget(self.tabs)
        self.setLayout(main_layout)

    def exit_to_auth(self):
        from auth_window import AuthWindow
        self.auth_window = AuthWindow(self.db)
        self.auth_window.show()
        self.close()

    def init_computers_tab(self):
        layout = QVBoxLayout()

        # Таблица компьютеров
        self.admin_computers_table = QTableWidget()
        self.admin_computers_table.setColumnCount(5)
        self.admin_computers_table.setHorizontalHeaderLabels([
            'ID', 'Статус', 'ОЗУ', 'Процессор', 'Видеокарта'
        ])
        self.admin_computers_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Управление статусом
        status_layout = QHBoxLayout()
        status_layout.addWidget(QLabel('Изменить статус:'))

        self.status_combo = QComboBox()
        self.status_combo.addItems(['Свободен', 'Занят', 'На обслуживании', 'Неисправен'])

        self.update_status_btn = QPushButton('Обновить статус')
        self.update_status_btn.clicked.connect(self.update_computer_status)

        status_layout.addWidget(self.status_combo)
        status_layout.addWidget(self.update_status_btn)
        status_layout.addStretch()

        layout.addWidget(QLabel('Все компьютеры:'))
        layout.addWidget(self.admin_computers_table)
        layout.addLayout(status_layout)

        self.computers_tab.setLayout(layout)

    def init_sessions_tab(self):
        layout = QVBoxLayout()

        # Таблица сеансов
        self.sessions_table = QTableWidget()
        self.sessions_table.setColumnCount(7)
        self.sessions_table.setHorizontalHeaderLabels([
            'ID', 'Компьютер', 'Клиент', 'Тариф', 'Начало', 'Конец', 'Стоимость'
        ])
        self.sessions_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        layout.addWidget(QLabel('Все сеансы:'))
        layout.addWidget(self.sessions_table)

        self.sessions_tab.setLayout(layout)

    def load_data(self):
        self.load_computers()
        self.load_sessions()

    def load_computers(self):
        computers = self.db.get_all_computers()
        self.admin_computers_table.setRowCount(len(computers))

        for row, computer in enumerate(computers):
            for col, data in enumerate(computer):
                item = QTableWidgetItem(str(data))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                # Подсветка статусов
                if col == 1:  # Статус
                    if data == 'Свободен':
                        item.setBackground(QColor(46, 204, 113))  # Зеленый
                    elif data == 'Занят':
                        item.setBackground(QColor(241, 196, 15))  # Желтый
                    elif data == 'На обслуживании':
                        item.setBackground(QColor(52, 152, 219))  # Синий
                    else:  # Неисправен
                        item.setBackground(QColor(231, 76, 60))  # Красный

                self.admin_computers_table.setItem(row, col, item)

    def load_sessions(self):
        sessions = self.db.get_all_sessions()
        self.sessions_table.setRowCount(len(sessions))

        for row, session in enumerate(sessions):
            for col, data in enumerate(session):
                item = QTableWidgetItem(str(data) if data else 'В процессе')
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.sessions_table.setItem(row, col, item)

    def update_computer_status(self):
        current_row = self.admin_computers_table.currentRow()
        if current_row == -1:
            QMessageBox.warning(self, 'Ошибка', 'Выберите компьютер')
            return

        computer_id = int(self.admin_computers_table.item(current_row, 0).text())
        status_name = self.status_combo.currentText()

        # Получаем код статуса по названию
        status_map = {'Свободен': 1, 'Занят': 2, 'На обслуживании': 3, 'Неисправен': 4}
        status_id = status_map.get(status_name, 1)

        self.db.update_computer_status(computer_id, status_id)
        self.load_computers()
        QMessageBox.information(self, 'Успех', 'Статус компьютера обновлен')