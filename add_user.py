import bcrypt
import aiosqlite
import asyncio

async def add_user(username, password):
    # Хешируем пароль
    hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    
    # Подключаемся к базе данных и добавляем пользователя
    async with aiosqlite.connect("users.db") as db:
        await db.execute("""
            INSERT INTO users (username, password) VALUES (?, ?)
        """, (username, hashed_password))
        await db.commit()
    print(f"Пользователь {username} добавлен.")

# Запрос данных и добавление пользователя
username = input("Введите логин нового пользователя: ")
password = input("Введите пароль нового пользователя: ")

# Запускаем добавление пользователя
asyncio.run(add_user(username, password))
