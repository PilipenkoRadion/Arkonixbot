import aiosqlite as sq


async def db_start():
    async with sq.connect("arkonix.db") as db:
        # Таблица для технической поддержки
        await db.execute("""
            CREATE TABLE IF NOT EXISTS support_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                contact TEXT,
                message TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица для багов и проблем
        await db.execute("""
            CREATE TABLE IF NOT EXISTS bug_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                contact TEXT,
                message TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица для регистраций
        await db.execute("""
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                name TEXT,
                phone TEXT,
                username TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица для анкет на работу (НОВОЕ!)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS job_applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                age TEXT,
                skills TEXT,
                experience TEXT,
                portfolio TEXT,
                motivation TEXT,
                username TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.commit()


# Функция для технической поддержки
async def add_support_request(name, contact, message):
    async with sq.connect("arkonix.db") as db:
        await db.execute(
            "INSERT INTO support_requests (name, contact, message) VALUES (?, ?, ?)",
            (name, contact, message),
        )
        await db.commit()


# Функция для багов/проблем
async def add_bug_report(name, contact, message):
    async with sq.connect("arkonix.db") as db:
        await db.execute(
            "INSERT INTO bug_reports (name, contact, message) VALUES (?, ?, ?)",
            (name, contact, message),
        )
        await db.commit()


# Функция для регистрации пользователей
async def add_registration(user_id, name, phone, username):
    async with sq.connect("arkonix.db") as db:
        await db.execute(
            "INSERT OR REPLACE INTO registrations (user_id, name, phone, username) VALUES (?, ?, ?, ?)",
            (user_id, name, phone, username),
        )
        await db.commit()


# Функция для анкет на работу (НОВОЕ!)
async def add_job_application(
    user_id, name, age, skills, experience, portfolio, motivation, username
):
    async with sq.connect("arkonix.db") as db:
        await db.execute(
            "INSERT INTO job_applications (user_id, name, age, skills, experience, portfolio, motivation, username) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (user_id, name, age, skills, experience, portfolio, motivation, username),
        )
        await db.commit()
