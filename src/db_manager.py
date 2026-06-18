import sqlite3
import os

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "tourism.db")

def get_db_connection():
    """Establish a connection to the SQLite database and enable foreign keys."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Create tables if they do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Cities
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        country TEXT NOT NULL,
        description TEXT,
        population INTEGER,
        climate TEXT
    );
    """)

    # 2. Tourist Places
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS places (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        description TEXT,
        category TEXT CHECK(category IN ('Historical', 'Nature', 'Adventure', 'Shopping', 'Food', 'Entertainment')) NOT NULL,
        entry_fee REAL NOT NULL,
        rating REAL CHECK(rating >= 0.0 AND rating <= 5.0) NOT NULL,
        FOREIGN KEY (city_id) REFERENCES cities (id) ON DELETE CASCADE
    );
    """)

    # 3. Tourists
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tourists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER NOT NULL,
        gender TEXT CHECK(gender IN ('Male', 'Female', 'Other')) NOT NULL,
        country TEXT NOT NULL
    );
    """)

    # 4. Bookings
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tourist_id INTEGER NOT NULL,
        place_id INTEGER NOT NULL,
        booking_date TEXT NOT NULL, -- YYYY-MM-DD
        visit_date TEXT NOT NULL,   -- YYYY-MM-DD
        cost REAL NOT NULL,
        status TEXT CHECK(status IN ('Confirmed', 'Completed', 'Cancelled')) NOT NULL,
        accommodation TEXT CHECK(accommodation IN ('Hotel', 'Hostel', 'Resort', 'None')) NOT NULL,
        transport TEXT CHECK(transport IN ('Flight', 'Train', 'Rental Car', 'None')) NOT NULL,
        FOREIGN KEY (tourist_id) REFERENCES tourists (id) ON DELETE CASCADE,
        FOREIGN KEY (place_id) REFERENCES places (id) ON DELETE CASCADE
    );
    """)

    # 5. Reviews
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tourist_id INTEGER NOT NULL,
        place_id INTEGER NOT NULL,
        rating INTEGER CHECK(rating >= 1 AND rating <= 5) NOT NULL,
        review_text TEXT NOT NULL,
        sentiment TEXT CHECK(sentiment IN ('Positive', 'Neutral', 'Negative')) NOT NULL,
        created_at TEXT NOT NULL, -- YYYY-MM-DD
        FOREIGN KEY (tourist_id) REFERENCES tourists (id) ON DELETE CASCADE,
        FOREIGN KEY (place_id) REFERENCES places (id) ON DELETE CASCADE
    );
    """)

    conn.commit()
    conn.close()

def clear_db():
    """Drop all tables to allow clean re-seeding."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS reviews;")
    cursor.execute("DROP TABLE IF EXISTS bookings;")
    cursor.execute("DROP TABLE IF EXISTS tourists;")
    cursor.execute("DROP TABLE IF EXISTS places;")
    cursor.execute("DROP TABLE IF EXISTS cities;")
    conn.commit()
    conn.close()
