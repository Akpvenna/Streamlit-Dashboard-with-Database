import sqlite3
import mysql.connector

# ==========================================
# PART 1: SQLITE FUNCTIONS (sqlite3)
# ==========================================

def sqlite_connect():
    return sqlite3.connect("wec_telemetry.db")

def sqlite_init():
    conn = None
    cur = None
    try:
        conn = sqlite_connect()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS wec_cars (
                car_number INT PRIMARY KEY,
                team_name TEXT,
                driver_name TEXT,
                manufacturer TEXT,
                vehicle_class TEXT,
                top_speed REAL,
                avg_kph REAL,
                laps_completed INT
            )
        """)
        conn.commit()
        return True, "SQLite connected and table ready."
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return False, f"SQLite Error: {e}"
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def sqlite_insert_car(car_number, team_name, driver_name, manufacturer, vehicle_class, top_speed, avg_kph, laps):
    conn = None
    cur = None
    try:
        conn = sqlite_connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO wec_cars VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (car_number, team_name, driver_name, manufacturer, vehicle_class, top_speed, avg_kph, laps)
        )
        conn.commit()
        return True, f"Car #{car_number} inserted into SQLite."
    except sqlite3.IntegrityError:
        if conn:
            conn.rollback()
        return False, f"Car #{car_number} already exists in SQLite."
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return False, f"SQLite Error: {e}"
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def sqlite_read_all():
    conn = None
    cur = None
    try:
        conn = sqlite_connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM wec_cars ORDER BY car_number ASC")
        return cur.fetchall()
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def sqlite_read_filtered(vehicle_class, min_speed, search_text):
    conn = None
    cur = None
    try:
        conn = sqlite_connect()
        cur = conn.cursor()
        like_term = f"%{search_text.strip()}%"
        if vehicle_class == "All":
            cur.execute("""
                SELECT * FROM wec_cars
                WHERE top_speed >= ?
                AND (CAST(car_number AS TEXT) LIKE ? OR team_name LIKE ? OR driver_name LIKE ?)
                ORDER BY car_number ASC
            """, (min_speed, like_term, like_term, like_term))
        else:
            cur.execute("""
                SELECT * FROM wec_cars
                WHERE vehicle_class = ? AND top_speed >= ?
                AND (CAST(car_number AS TEXT) LIKE ? OR team_name LIKE ? OR driver_name LIKE ?)
                ORDER BY car_number ASC
            """, (vehicle_class, min_speed, like_term, like_term, like_term))
        return cur.fetchall()
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def sqlite_get_car(car_number):
    conn = None
    cur = None
    try:
        conn = sqlite_connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM wec_cars WHERE car_number = ?", (car_number,))
        return cur.fetchone()
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def sqlite_update_car(car_number, team_name, driver_name, manufacturer, vehicle_class, top_speed, avg_kph, laps):
    conn = None
    cur = None
    try:
        conn = sqlite_connect()
        cur = conn.cursor()
        cur.execute("""
            UPDATE wec_cars
            SET team_name = ?, driver_name = ?, manufacturer = ?,
                vehicle_class = ?, top_speed = ?, avg_kph = ?, laps_completed = ?
            WHERE car_number = ?
        """, (team_name, driver_name, manufacturer, vehicle_class, top_speed, avg_kph, laps, car_number))
        conn.commit()
        return True, f"Car #{car_number} updated in SQLite."
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return False, f"SQLite Update Error: {e}"
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def sqlite_delete_car(car_number):
    conn = None
    cur = None
    try:
        conn = sqlite_connect()
        cur = conn.cursor()
        cur.execute("DELETE FROM wec_cars WHERE car_number = ?", (car_number,))
        conn.commit()
        return True, f"Car #{car_number} deleted from SQLite."
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return False, f"SQLite Delete Error: {e}"
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


# ==========================================
# PART 2: MYSQL FUNCTIONS (mysql.connector)
# ==========================================

def mysql_connect(use_db=True):
    if use_db:
        return mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="root123",
            database="wec_db"
        )
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="root123"
    )

def mysql_init():
    conn = None
    cur = None
    try:
        conn = mysql_connect(use_db=False)
        cur = conn.cursor()
        cur.execute("CREATE DATABASE IF NOT EXISTS wec_db")
        cur.execute("USE wec_db")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS wec_cars (
                car_number INT PRIMARY KEY,
                team_name VARCHAR(100),
                driver_name VARCHAR(100),
                manufacturer VARCHAR(50),
                vehicle_class VARCHAR(50),
                top_speed FLOAT,
                avg_kph FLOAT,
                laps_completed INT
            )
        """)
        conn.commit()
        return True, "MySQL connected and table ready."
    except mysql.connector.Error as e:
        if conn:
            conn.rollback()
        return False, f"MySQL Error: {e}"
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def mysql_insert_car(car_number, team_name, driver_name, manufacturer, vehicle_class, top_speed, avg_kph, laps):
    conn = None
    cur = None
    try:
        conn = mysql_connect()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO wec_cars
            (car_number, team_name, driver_name, manufacturer, vehicle_class, top_speed, avg_kph, laps_completed)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (car_number, team_name, driver_name, manufacturer, vehicle_class, top_speed, avg_kph, laps))
        conn.commit()
        return True, f"Car #{car_number} inserted into MySQL."
    except mysql.connector.IntegrityError:
        if conn:
            conn.rollback()
        return False, f"Car #{car_number} already exists in MySQL."
    except mysql.connector.Error as e:
        if conn:
            conn.rollback()
        return False, f"MySQL Error: {e}"
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def mysql_read_all():
    conn = None
    cur = None
    try:
        conn = mysql_connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM wec_cars ORDER BY car_number ASC")
        return cur.fetchall()
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def mysql_read_filtered(vehicle_class, min_speed, search_text):
    conn = None
    cur = None
    try:
        conn = mysql_connect()
        cur = conn.cursor()
        like_term = f"%{search_text.strip()}%"
        if vehicle_class == "All":
            cur.execute("""
                SELECT * FROM wec_cars
                WHERE top_speed >= %s
                AND (CAST(car_number AS CHAR) LIKE %s OR team_name LIKE %s OR driver_name LIKE %s)
                ORDER BY car_number ASC
            """, (min_speed, like_term, like_term, like_term))
        else:
            cur.execute("""
                SELECT * FROM wec_cars
                WHERE vehicle_class = %s AND top_speed >= %s
                AND (CAST(car_number AS CHAR) LIKE %s OR team_name LIKE %s OR driver_name LIKE %s)
                ORDER BY car_number ASC
            """, (vehicle_class, min_speed, like_term, like_term, like_term))
        return cur.fetchall()
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def mysql_get_car(car_number):
    conn = None
    cur = None
    try:
        conn = mysql_connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM wec_cars WHERE car_number = %s", (car_number,))
        return cur.fetchone()
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def mysql_update_car(car_number, team_name, driver_name, manufacturer, vehicle_class, top_speed, avg_kph, laps):
    conn = None
    cur = None
    try:
        conn = mysql_connect()
        cur = conn.cursor()
        cur.execute("""
            UPDATE wec_cars
            SET team_name = %s, driver_name = %s, manufacturer = %s,
                vehicle_class = %s, top_speed = %s, avg_kph = %s, laps_completed = %s
            WHERE car_number = %s
        """, (team_name, driver_name, manufacturer, vehicle_class, top_speed, avg_kph, laps, car_number))
        conn.commit()
        return True, f"Car #{car_number} updated in MySQL."
    except mysql.connector.Error as e:
        if conn:
            conn.rollback()
        return False, f"MySQL Update Error: {e}"
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def mysql_delete_car(car_number):
    conn = None
    cur = None
    try:
        conn = mysql_connect()
        cur = conn.cursor()
        cur.execute("DELETE FROM wec_cars WHERE car_number = %s", (car_number,))
        conn.commit()
        return True, f"Car #{car_number} deleted from MySQL."
    except mysql.connector.Error as e:
        if conn:
            conn.rollback()
        return False, f"MySQL Delete Error: {e}"
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()