import sqlite3
from datetime import datetime


class Database:
    def __init__(self):
        self.conn = sqlite3.connect('pc_club.db')
        self.create_tables()
        self.insert_sample_data()

    def create_tables(self):
        cursor = self.conn.cursor()

        # Сотрудники (администраторы)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Сотрудник (
                Код_сотрудника INTEGER PRIMARY KEY AUTOINCREMENT,
                Имя TEXT NOT NULL,
                Фамилия TEXT NOT NULL,
                Логин TEXT UNIQUE NOT NULL,
                Пароль TEXT NOT NULL,
                Роль TEXT DEFAULT 'admin'
            )
        ''')

        # Клиенты
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Клиент (
                Код_клиента INTEGER PRIMARY KEY AUTOINCREMENT,
                Имя TEXT NOT NULL,
                Фамилия TEXT NOT NULL,
                Логин TEXT UNIQUE NOT NULL,
                Пароль TEXT NOT NULL,
                Баланс REAL DEFAULT 0.0
            )
        ''')

        # Статусы компьютеров
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Статус (
                Код_статуса INTEGER PRIMARY KEY AUTOINCREMENT,
                Название_статуса TEXT NOT NULL
            )
        ''')

        # Тарифы
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Тариф (
                Код_тарифа INTEGER PRIMARY KEY AUTOINCREMENT,
                Название_тарифа TEXT NOT NULL,
                Цена_в_час REAL NOT NULL
            )
        ''')

        # Компьютеры
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Компьютер (
                Код_компьютера INTEGER PRIMARY KEY AUTOINCREMENT,
                Код_статуса INTEGER,
                ОЗУ TEXT NOT NULL,
                Процессор TEXT NOT NULL,
                Видеокарта TEXT NOT NULL,
                FOREIGN KEY (Код_статуса) REFERENCES Статус (Код_статуса)
            )
        ''')

        # Сеансы
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Сеанс (
                Код_сеанса INTEGER PRIMARY KEY AUTOINCREMENT,
                Код_компьютера INTEGER,
                Код_тарифа INTEGER,
                Код_клиента INTEGER,
                Время_начала DATETIME,
                Время_конца DATETIME,
                Цена REAL,
                FOREIGN KEY (Код_компьютера) REFERENCES Компьютер (Код_компьютера),
                FOREIGN KEY (Код_тарифа) REFERENCES Тариф (Код_тарифа),
                FOREIGN KEY (Код_клиента) REFERENCES Клиент (Код_клиента)
            )
        ''')

        # Категории товаров
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Категория_товара (
                Код_категории INTEGER PRIMARY KEY AUTOINCREMENT,
                Название_категории TEXT NOT NULL
            )
        ''')

        # Товары
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Товар (
                Код_товара INTEGER PRIMARY KEY AUTOINCREMENT,
                Код_категории INTEGER,
                Название_товара TEXT NOT NULL,
                Количество INTEGER NOT NULL,
                Цена REAL NOT NULL,
                FOREIGN KEY (Код_категории) REFERENCES Категория_товара (Код_категории)
            )
        ''')

        # Чеки
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Чек (
                Код_чека INTEGER PRIMARY KEY AUTOINCREMENT,
                Код_товара INTEGER,
                Код_клиента INTEGER,
                Время DATETIME,
                Сумма REAL NOT NULL,
                Количество INTEGER NOT NULL,
                FOREIGN KEY (Код_товара) REFERENCES Товар (Код_товара),
                FOREIGN KEY (Код_клиента) REFERENCES Клиент (Код_клиента)
            )
        ''')

        self.conn.commit()

    def insert_sample_data(self):
        cursor = self.conn.cursor()

        # Проверяем, есть ли уже данные
        cursor.execute("SELECT COUNT(*) FROM Сотрудник")
        if cursor.fetchone()[0] == 0:
            # Добавляем администратора
            cursor.execute('''
                INSERT INTO Сотрудник (Имя, Фамилия, Логин, Пароль) 
                VALUES (?, ?, ?, ?)
            ''', ('Админ', 'Админов', 'admin', 'admin123'))

            # Добавляем тестового клиента
            cursor.execute('''
                INSERT INTO Клиент (Имя, Фамилия, Логин, Пароль, Баланс) 
                VALUES (?, ?, ?, ?, ?)
            ''', ('Иван', 'Иванов', 'client', 'client123', 1000.0))

            # Статусы
            statuses = ['Свободен', 'Занят', 'На обслуживании', 'Неисправен']
            for status in statuses:
                cursor.execute('INSERT INTO Статус (Название_статуса) VALUES (?)', (status,))

            # Тарифы
            tariffs = [
                ('Стандарт', 50.0),
                ('Премиум', 80.0),
                ('Игровой', 120.0)
            ]
            for tariff in tariffs:
                cursor.execute('INSERT INTO Тариф (Название_тарифа, Цена_в_час) VALUES (?, ?)', tariff)

            # Компьютеры
            computers = [
                (1, '16GB', 'Intel i5', 'GTX 1660'),
                (1, '32GB', 'Intel i7', 'RTX 3060'),
                (1, '16GB', 'AMD Ryzen 5', 'RX 580'),
                (1, '64GB', 'Intel i9', 'RTX 4080')
            ]
            for computer in computers:
                cursor.execute('''
                    INSERT INTO Компьютер (Код_статуса, ОЗУ, Процессор, Видеокарта) 
                    VALUES (?, ?, ?, ?)
                ''', computer)

            # Категории товаров
            categories = ['Напитки', 'Закуски', 'Игры']
            for category in categories:
                cursor.execute('INSERT INTO Категория_товара (Название_категории) VALUES (?)', (category,))

            # Товары
            products = [
                (1, 'Кола', 50, 80.0),
                (1, 'Кофе', 30, 120.0),
                (2, 'Чипсы', 40, 60.0),
                (2, 'Шоколад', 25, 45.0),
                (3, 'CS:GO', 10, 500.0)
            ]
            for product in products:
                cursor.execute('''
                    INSERT INTO Товар (Код_категории, Название_товара, Количество, Цена) 
                    VALUES (?, ?, ?, ?)
                ''', product)

            self.conn.commit()

    def authenticate_user(self, login, password):
        cursor = self.conn.cursor()

        # Проверяем сотрудника
        cursor.execute('''
            SELECT Код_сотрудника, Имя, Фамилия, Роль 
            FROM Сотрудник 
            WHERE Логин = ? AND Пароль = ?
        ''', (login, password))
        employee = cursor.fetchone()

        if employee:
            return {
                'type': 'employee',
                'id': employee[0],
                'name': employee[1],
                'surname': employee[2],
                'role': employee[3]
            }

        # Проверяем клиента
        cursor.execute('''
            SELECT Код_клиента, Имя, Фамилия, Баланс 
            FROM Клиент 
            WHERE Логин = ? AND Пароль = ?
        ''', (login, password))
        client = cursor.fetchone()

        if client:
            return {
                'type': 'client',
                'id': client[0],
                'name': client[1],
                'surname': client[2],
                'balance': client[3]
            }

        return None

    def register_client(self, name, surname, login, password):
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO Клиент (Имя, Фамилия, Логин, Пароль, Баланс)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, surname, login, password, 0.0))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_available_computers(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT к.Код_компьютера, к.ОЗУ, к.Процессор, к.Видеокарта, т.Название_тарифа, т.Цена_в_час
            FROM Компьютер к
            JOIN Статус с ON к.Код_статуса = с.Код_статуса
            JOIN Тариф т ON т.Код_тарифа = 1
            WHERE с.Название_статуса = 'Свободен'
        ''')
        return cursor.fetchall()

    def start_session(self, computer_id, tariff_id, client_id):
        cursor = self.conn.cursor()
        start_time = datetime.now()

        cursor.execute('''
            INSERT INTO Сеанс (Код_компьютера, Код_тарифа, Код_клиента, Время_начала)
            VALUES (?, ?, ?, ?)
        ''', (computer_id, tariff_id, client_id, start_time))

        # Обновляем статус компьютера на "Занят"
        cursor.execute('''
            UPDATE Компьютер SET Код_статуса = 2 WHERE Код_компьютера = ?
        ''', (computer_id,))

        self.conn.commit()
        return cursor.lastrowid

    def end_session(self, session_id):
        cursor = self.conn.cursor()
        end_time = datetime.now()

        # Получаем информацию о сеансе
        cursor.execute('''
            SELECT с.Время_начала, т.Цена_в_час, с.Код_компьютера
            FROM Сеанс с
            JOIN Тариф т ON с.Код_тарифа = т.Код_тарифа
            WHERE с.Код_сеанса = ?
        ''', (session_id,))

        session_data = cursor.fetchone()
        if session_data:
            start_time = datetime.fromisoformat(session_data[0])
            hours = (end_time - start_time).total_seconds() / 3600
            price = hours * session_data[1]

            # Обновляем сеанс
            cursor.execute('''
                UPDATE Сеанс 
                SET Время_конца = ?, Цена = ?
                WHERE Код_сеанса = ?
            ''', (end_time, price, session_id))

            # Обновляем статус компьютера на "Свободен"
            cursor.execute('''
                UPDATE Компьютер SET Код_статуса = 1 WHERE Код_компьютера = ?
            ''', (session_data[2],))

            self.conn.commit()
            return price

        return 0

    def get_products(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT т.Код_товара, к.Название_категории, т.Название_товара, т.Количество, т.Цена
            FROM Товар т
            JOIN Категория_товара к ON т.Код_категории = к.Код_категории
            WHERE т.Количество > 0
        ''')
        return cursor.fetchall()

    def buy_product(self, product_id, client_id, quantity):
        cursor = self.conn.cursor()

        # Получаем информацию о товаре
        cursor.execute('SELECT Цена, Количество FROM Товар WHERE Код_товара = ?', (product_id,))
        product = cursor.fetchone()

        if product and product[1] >= quantity:
            total_price = product[0] * quantity

            # Создаем чек
            cursor.execute('''
                INSERT INTO Чек (Код_товара, Код_клиента, Время, Сумма, Количество)
                VALUES (?, ?, ?, ?, ?)
            ''', (product_id, client_id, datetime.now(), total_price, quantity))

            # Обновляем количество товара
            cursor.execute('''
                UPDATE Товар SET Количество = Количество - ? WHERE Код_товара = ?
            ''', (quantity, product_id))

            self.conn.commit()
            return total_price

        return 0

    def get_client_sessions(self, client_id):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT с.Код_сеанса, к.Код_компьютера, т.Название_тарифа, с.Время_начала, с.Время_конца, с.Цена
            FROM Сеанс с
            JOIN Компьютер к ON с.Код_компьютера = к.Код_компьютера
            JOIN Тариф т ON с.Код_тарифа = т.Код_тарифа
            WHERE с.Код_клиента = ?
            ORDER BY с.Время_начала DESC
        ''', (client_id,))
        return cursor.fetchall()

    def get_all_computers(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT к.Код_компьютера, с.Название_статуса, к.ОЗУ, к.Процессор, к.Видеокарта
            FROM Компьютер к
            JOIN Статус с ON к.Код_статуса = с.Код_статуса
        ''')
        return cursor.fetchall()

    def update_computer_status(self, computer_id, status_id):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE Компьютер SET Код_статуса = ? WHERE Код_компьютера = ?
        ''', (status_id, computer_id))
        self.conn.commit()

    def get_all_sessions(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT с.Код_сеанса, к.Код_компьютера, кл.Имя || ' ' || кл.Фамилия, 
                   т.Название_тарифа, с.Время_начала, с.Время_конца, с.Цена
            FROM Сеанс с
            JOIN Компьютер к ON с.Код_компьютера = к.Код_компьютера
            JOIN Клиент кл ON с.Код_клиента = кл.Код_клиента
            JOIN Тариф т ON с.Код_тарифа = т.Код_тарифа
            ORDER BY с.Время_начала DESC
        ''')
        return cursor.fetchall()

    def close(self):
        self.conn.close()

    def update_client_balance(self, client_id, amount):
        """Обновление баланса клиента"""
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE Клиент SET Баланс = Баланс + ? WHERE Код_клиента = ?
        ''', (amount, client_id))
        self.conn.commit()

    def get_client_balance(self, client_id):
        """Получение баланса клиента"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT Баланс FROM Клиент WHERE Код_клиента = ?', (client_id,))
        result = cursor.fetchone()
        return result[0] if result else 0