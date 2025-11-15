from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QMessageBox, QTabWidget, QHeaderView,
                             QSpinBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont


# noinspection PyUnresolvedReferences,PyAttributeOutsideInit,PyUnusedLocal,PyShadowingNames
class ClientWindow(QWidget):
    def __init__(self, db, user_data):
        super().__init__()
        self.tabs = None
        self.db = db
        self.user_data = user_data
        self.current_session = None
        self.init_ui()
        self.load_data()

        # Таймер для обновления времени сеанса
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_session_time)
        self.timer.start(1000)  # Обновление каждую секунду

    def init_ui(self):
        self.setWindowTitle(f'ПК Клуб - Клиент ({self.user_data["name"]} {self.user_data["surname"]})')
        self.setMinimumSize(1200, 800)
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #2c3e50, stop: 1 #34495e);
                color: white;
            }
            QTabWidget::pane {
                border: 2px solid #3498db;
                border-radius: 10px;
                background-color: rgba(255, 255, 255, 0.05);
            }
            QTabBar::tab {
                background-color: #34495e;
                color: white;
                padding: 10px 20px;
                border: 1px solid #3498db;
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QTabBar::tab:selected {
                background-color: #3498db;
            }
            QTableWidget {
                background-color: rgba(255, 255, 255, 0.05);
                border: 1px solid #3498db;
                border-radius: 10px;
                gridline-color: #3498db;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #3498db;
            }
            QHeaderView::section {
                background-color: #3498db;
                color: white;
                padding: 10px;
                border: none;
            }
            QPushButton {
                background-color: #3498db;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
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
            QPushButton:disabled {
                background-color: #7f8c8d;
            }
        """)

        layout = QVBoxLayout()

        # Заголовок
        header = QLabel(f'Добро пожаловать, {self.user_data["name"]} {self.user_data["surname"]}!')
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        header.setStyleSheet("color: #3498db; margin: 20px;")

        # Информация о балансе
        self.balance_label = QLabel(f'Баланс: {self.user_data["balance"]} руб.')
        self.balance_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.balance_label.setFont(QFont('Arial', 16))
        self.balance_label.setStyleSheet("color: #2ecc71; margin: 10px;")

        # Текущий сеанс
        self.session_label = QLabel('Сеанс не активен')
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.session_label.setFont(QFont('Arial', 14))
        self.session_label.setStyleSheet("color: #e74c3c; margin: 10px;")

        # Вкладки
        self.tabs = QTabWidget()

        # Вкладка компьютеров
        self.computers_tab = QWidget()
        self.init_computers_tab()

        # Вкладка магазина
        self.shop_tab = QWidget()
        self.init_shop_tab()

        # Вкладка истории
        self.history_tab = QWidget()
        self.init_history_tab()

        self.tabs.addTab(self.computers_tab, "Компьютеры")
        self.tabs.addTab(self.shop_tab, "Магазин")
        self.tabs.addTab(self.history_tab, "История")

        layout.addWidget(header)
        layout.addWidget(self.balance_label)
        layout.addWidget(self.session_label)
        layout.addWidget(self.tabs)

        self.setLayout(layout)

    def init_computers_tab(self):
        layout = QVBoxLayout()

        # Таблица компьютеров
        self.computers_table = QTableWidget()
        self.computers_table.setColumnCount(6)
        self.computers_table.setHorizontalHeaderLabels([
            'ID', 'ОЗУ', 'Процессор', 'Видеокарта', 'Тариф', 'Цена в час'
        ])
        self.computers_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Кнопки
        buttons_layout = QHBoxLayout()
        self.start_session_btn = QPushButton('Начать сеанс')
        self.start_session_btn.clicked.connect(self.start_session)
        self.end_session_btn = QPushButton('Завершить сеанс')
        self.end_session_btn.clicked.connect(self.end_session)
        self.end_session_btn.setEnabled(False)

        buttons_layout.addWidget(self.start_session_btn)
        buttons_layout.addWidget(self.end_session_btn)
        buttons_layout.addStretch()

        layout.addWidget(QLabel('Доступные компьютеры:'))
        layout.addWidget(self.computers_table)
        layout.addLayout(buttons_layout)

        self.computers_tab.setLayout(layout)

    def init_shop_tab(self):
        layout = QVBoxLayout()

        # Таблица товаров
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(5)
        self.products_table.setHorizontalHeaderLabels([
            'ID', 'Категория', 'Название', 'Количество', 'Цена'
        ])
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Покупка товара
        buy_layout = QHBoxLayout()
        buy_layout.addWidget(QLabel('Количество:'))
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setMinimum(1)
        self.quantity_spin.setMaximum(100)

        self.buy_btn = QPushButton('Купить')
        self.buy_btn.clicked.connect(self.buy_product)

        buy_layout.addWidget(self.quantity_spin)
        buy_layout.addWidget(self.buy_btn)
        buy_layout.addStretch()

        layout.addWidget(QLabel('Доступные товары:'))
        layout.addWidget(self.products_table)
        layout.addLayout(buy_layout)

        self.shop_tab.setLayout(layout)

    def init_history_tab(self):
        layout = QVBoxLayout()

        # Таблица истории
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(6)
        self.history_table.setHorizontalHeaderLabels([
            'ID сеанса', 'Компьютер', 'Тариф', 'Начало', 'Конец', 'Стоимость'
        ])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        layout.addWidget(QLabel('История сеансов:'))
        layout.addWidget(self.history_table)

        self.history_tab.setLayout(layout)

    def load_data(self):
        self.load_computers()
        self.load_products()
        self.load_history()
        self.check_active_session()

    def load_computers(self):
        computers = self.db.get_available_computers()
        self.computers_table.setRowCount(len(computers))

        for row, computer in enumerate(computers):
            for col, data in enumerate(computer):
                item = QTableWidgetItem(str(data))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.computers_table.setItem(row, col, item)

    def load_products(self):
        products = self.db.get_products()
        self.products_table.setRowCount(len(products))

        for row, product in enumerate(products):
            for col, data in enumerate(product):
                item = QTableWidgetItem(str(data))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.products_table.setItem(row, col, item)

    def load_history(self):
        sessions = self.db.get_client_sessions(self.user_data['id'])
        self.history_table.setRowCount(len(sessions))

        for row, session in enumerate(sessions):
            for col, data in enumerate(session):
                item = QTableWidgetItem(str(data) if data else 'В процессе')
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.history_table.setItem(row, col, item)

    def check_active_session(self):
        sessions = self.db.get_client_sessions(self.user_data['id'])
        for session in sessions:
            if session[5] is None:  # Если время окончания None
                self.current_session = session[0]
                self.start_session_btn.setEnabled(False)
                self.end_session_btn.setEnabled(True)
                self.session_label.setText('Сеанс активен')
                self.session_label.setStyleSheet("color: #2ecc71; margin: 10px;")
                break

    def start_session(self):
        current_row = self.computers_table.currentRow()
        if current_row == -1:
            QMessageBox.warning(self, 'Ошибка', 'Выберите компьютер')
            return

        # Проверяем баланс
        if self.user_data['balance'] <= 0:
            QMessageBox.warning(self, 'Ошибка', 'Недостаточно средств на балансе')
            return

        computer_id = int(self.computers_table.item(current_row, 0).text())
        tariff_id = 1  # Упрощенно - всегда стандартный тариф

        session_id = self.db.start_session(computer_id, tariff_id, self.user_data['id'])
        if session_id:
            self.current_session = session_id
            self.start_session_btn.setEnabled(False)
            self.end_session_btn.setEnabled(True)
            self.session_label.setText('Сеанс активен')
            self.session_label.setStyleSheet("color: #2ecc71; margin: 10px;")
            self.load_computers()
            QMessageBox.information(self, 'Успех', 'Сеанс начат!')

    def end_session(self):
        def end_session(self):
            if self.current_session:
                price = self.db.end_session(self.current_session)

                # Обновляем баланс
                self.db.update_client_balance(self.user_data['id'], -price)

                # Обновляем отображение баланса
                new_balance = self.db.get_client_balance(self.user_data['id'])
                self.user_data['balance'] = new_balance
                self.balance_label.setText(f'Баланс: {new_balance:.2f} руб.')

                self.current_session = None
                self.start_session_btn.setEnabled(True)
                self.end_session_btn.setEnabled(False)
                self.session_label.setText('Сеанс не активен')
                self.session_label.setStyleSheet("color: #e74c3c; margin: 10px;")
                self.load_computers()
                self.load_history()
                QMessageBox.information(self, 'Успех', f'Сеанс завершен. Стоимость: {price:.2f} руб.')

    def buy_product(self):
        current_row = self.products_table.currentRow()
        if current_row == -1:
            QMessageBox.warning(self, 'Ошибка', 'Выберите товар')
            return

        product_id = int(self.products_table.item(current_row, 0).text())
        quantity = self.quantity_spin.value()

        total_price = self.db.buy_product(product_id, self.user_data['id'], quantity)
        if total_price > 0:
            # Обновляем баланс
            self.db.update_client_balance(self.user_data['id'], -total_price)

            # Обновляем отображение баланса
            new_balance = self.db.get_client_balance(self.user_data['id'])
            self.user_data['balance'] = new_balance
            self.balance_label.setText(f'Баланс: {new_balance:.2f} руб.')

            self.load_products()
            QMessageBox.information(self, 'Успех', f'Покупка совершена! Сумма: {total_price} руб.')
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось совершить покупку')
