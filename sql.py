import sqlite3
import time
from datetime import datetime, timedelta


conn = sqlite3.connect('database.db')
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS users
                (user_id INTEGER PRIMARY KEY,
                 expiry_time INTEGER,
                 expiry_count INTEGER)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS admins
                (user_id INTEGER PRIMARY KEY,
                 added_by INTEGER,
                 added_time INTEGER)''')

conn.commit()



def is_admin(user_id: int) -> bool:
    """Проверяет наличие пользователя в таблице админов"""
    cursor.execute("SELECT user_id FROM admins WHERE user_id = ?", (user_id,))
    return cursor.fetchone() is not None

def is_user_in_database(user_id: int) -> bool:
    """Проверяет наличие пользователя в базе данных"""
    cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    return cursor.fetchone() is not None

async def add_to_db(user_id: str, days: int = 0, count_messages: int = 0):
    expiry_time = int(time.time()) + days*86400  # 86400 = 24 часа
    expiry_count = count_messages

    
    if is_user_in_database(user_id):
        cursor.execute("SELECT expiry_time, expiry_count FROM users WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        if result:
            if result[0]:
                if int(time.time()) < result[0]:
                    expiry_time = result[0] + days*86400
        
            if result[1]:
                expiry_count += result[1]

    
    cursor.execute("INSERT OR REPLACE INTO users (user_id, expiry_time, expiry_count) VALUES (?, ?, ?)",
                  (user_id, expiry_time, expiry_count))
    conn.commit()

def get_user_data(user_id: int) -> str | None:
    """Возвращает все данные пользователя из БД"""
    cursor.execute("SELECT user_id, expiry_time, expiry_count FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    if user:
        if is_user_in_database(user_id):
            result = ""
            if user[1] > int(time.time()):
                result += "⏰ Время окончания подписки - " + datetime.fromtimestamp(user[1]).strftime('%d.%m.%Y %H:%M') + "\n"
            if user[2] > 0 or result == "":
                result += f"✍️ Сообщений осталось: {user[2]}\n"
                if user[1] > int(time.time()):
                    result += f"(Сообщения тратятся после истечения подписки)\n"
            return result
    return None

# Проверка активной подписки
def has_active_subscription(user_id: int) -> bool:
    """Проверяет наличие активной подписки"""

    if is_user_in_database(user_id) == 0: 
        return False

    cursor.execute("SELECT expiry_time FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    if result and result[0]:
        if datetime.now().timestamp() < result[0]:
            return True
        else:
            cursor.execute("SELECT expiry_count FROM users WHERE user_id = ?", (user_id,))
            result = cursor.fetchone()
            if result and result[0]:
                return result[0] > 0

    return False

async def decrease_user_count(user_id: int) -> None:
    cursor.execute("SELECT expiry_time FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    if result and result[0]:
        if datetime.now().timestamp() < result[0]:
            return
        else:
            cursor.execute('''UPDATE users 
                    SET expiry_count = expiry_count - 1 
                    WHERE user_id = ?''', (user_id,))
            conn.commit()



async def add_admin(user_id: int, added_by: int):
    """Добавляет администратора"""
    cursor.execute("INSERT OR REPLACE INTO admins (user_id, added_by, added_time) VALUES (?, ?, ?)",
                  (user_id, added_by, int(time.time())))
    conn.commit()

async def remove_admin(user_id: int):
    """Удаляет администратора"""
    cursor.execute("DELETE FROM admins WHERE user_id = ?", (user_id,))
    conn.commit()

async def remove_user(user_id: int):
    """Удаляет пользователя"""
    cursor.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
    conn.commit()


def list_admins_handler():
    cursor.execute("SELECT user_id, added_by, added_time FROM admins")
    admins = cursor.fetchall()
    
    admin_list = "📋 Список администраторов:\n\n"
    
    for admin in admins:
        
        user_name = f"ID: {admin[0]}"
            
        added_by = f"добавлен: ID {admin[1]}"
        add_time = datetime.fromtimestamp(admin[2]).strftime('%d.%m.%Y %H:%M')

        admin_list += f"👤 {user_name}\n {added_by}\n⏰ {add_time}\n\n"

    return (admin_list)

def list_users_handler():
    cursor.execute("SELECT user_id, expiry_time, expiry_count FROM users")
    users = cursor.fetchall()
    
    admin_list = "🥰 Список пользователей:\n\n"
    
    for user in users:
        
        user_name = f"ID: {user[0]}"
        expiry_time = datetime.fromtimestamp(user[1]).strftime('%d.%m.%Y %H:%M')
        expiry_count = f"Сообщений осталось: {user[2]}"
        
        admin_list += f"👤 {user_name}\n⏰ - время конца - {expiry_time}\n✍️ {expiry_count}\n\n"

    return (admin_list)