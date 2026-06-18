import os
from src.db_manager import init_db, DB_PATH, get_db_connection
from src.mock_data_generator import generate_mock_data
from src.gui import TourismAnalyzerApp

def ensure_database_populated():
    """Verify that SQLite database exists and is populated. Seeding default data if empty."""
    # 1. Initialize schema
    init_db()
    
    # 2. Check if cities table has data
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM cities;")
        city_count = cursor.fetchone()[0]
    except Exception as e:
        print(f"Error checking cities: {e}")
        city_count = 0
    finally:
        conn.close()
        
    if city_count == 0:
        print("Database is empty. Populating default mock data...")
        try:
            generate_mock_data(num_tourists=100, num_bookings=400)
        except Exception as e:
            print(f"Error seeding mock data during startup: {e}")
    else:
        print("Database loaded successfully.")

def main():
    print("Initializing Tourism Analyzer...")
    ensure_database_populated()
    
    print("Launching Desktop UI...")
    app = TourismAnalyzerApp()
    app.mainloop()

if __name__ == "__main__":
    main()
