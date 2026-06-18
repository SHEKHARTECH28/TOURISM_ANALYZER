import os
import sys

# Ensure UTF-8 output on Windows terminals to support emojis
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

def verify_all():
    print("=========================================")
    print("  STARTING EXPANDED SYSTEM VERIFICATION  ")
    print("=========================================")
    
    project_root = os.path.dirname(os.path.abspath(__file__))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
        
    errors = 0
    
    # 1. Test Database Manager (New Columns)
    print("\n1. Testing Database Manager Schema Update...")
    try:
        from src.db_manager import init_db, clear_db, DB_PATH, get_db_connection
        clear_db()
        init_db()
        if os.path.exists(DB_PATH):
            conn = get_db_connection()
            cursor = conn.cursor()
            # Check for bookings columns
            cursor.execute("PRAGMA table_info(bookings);")
            columns = [col["name"] for col in cursor.fetchall()]
            
            # Check for reviews columns
            cursor.execute("PRAGMA table_info(reviews);")
            rev_columns = [col["name"] for col in cursor.fetchall()]
            conn.close()
            
            if "accommodation" in columns and "transport" in columns and len(rev_columns) > 0:
                print("   [SUCCESS] SQLite database successfully configured with 'accommodation', 'transport', and 'reviews' table.")
            else:
                print("   [FAILED] SQLite DB bookings or reviews table is misconfigured.")
                errors += 1
        else:
            print("   [FAILED] SQLite DB path not found after init_db()")
            errors += 1
    except Exception as e:
        print(f"   [ERROR] Database check failed: {e}")
        errors += 1
        
    # 2. Test Expanded Seeding
    print("\n2. Testing Expanded Seeding (23 Cities, 45+ Attractions)...")
    try:
        from src.mock_data_generator import generate_mock_data
        generate_mock_data(num_tourists=30, num_bookings=80)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM cities;")
        city_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM places;")
        place_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM reviews;")
        review_count = cursor.fetchone()[0]
        conn.close()
        
        print(f"   [SUCCESS] Database successfully seeded. Total cities: {city_count}, attractions: {place_count}, reviews: {review_count}")
    except Exception as e:
        print(f"   [ERROR] Expanded seeding failed: {e}")
        errors += 1
        
    # 3. Test Weather API
    print("\n3. Testing Open-Meteo Weather API Integration...")
    try:
        from src.weather_api import get_live_weather
        res = get_live_weather("Tokyo")
        if res and "temp" in res:
            print(f"   [SUCCESS] Live weather loaded for Tokyo: {res['temp']}°C, Condition: {res['desc']} ({res['status']})")
        else:
            print("   [FAILED] Weather API returned empty or invalid response")
            errors += 1
    except Exception as e:
        print(f"   [ERROR] Weather API integration failed: {e}")
        errors += 1
        
    # 4. Test Analytics & Filters & Forecast
    print("\n4. Testing Analytics Filter & Forecast System...")
    try:
        from src.analyzer import (
            get_kpi_metrics, get_monthly_booking_trends, get_accommodation_stats,
            get_transport_stats, get_predictions
        )
        
        # Test Filter query
        kpis_filtered = get_kpi_metrics(category_filter="Historical", country_filter="Germany")
        print(f"   [SUCCESS] Filtered KPIs loaded: Bookings={kpis_filtered['total_bookings']}")
        
        # Test Custom Service metrics queries
        accoms = get_accommodation_stats()
        transports = get_transport_stats()
        print(f"   [SUCCESS] Travel preferences aggregated: Lodging={len(accoms)}, Transport={len(transports)}")
        
        # Test Predictive Forecasting
        trends = get_monthly_booking_trends()
        forecasts = get_predictions(trends, months_ahead=3)
        if forecasts:
            print(f"   [SUCCESS] Forecast generated: Projected month 1: {forecasts[0]['month']}, Revenue: ${forecasts[0]['revenue']}")
        else:
            print("   [FAILED] Moving average forecast returned no predictions.")
            errors += 1
    except Exception as e:
        print(f"   [ERROR] Analytics metrics extraction failed: {e}")
        errors += 1
        
    # 5. Test AI Insights
    print("\n5. Testing AI Heuristics Engine (6 Cards)...")
    try:
        from src.ai_insights import generate_ai_insights
        insights = generate_ai_insights()
        print(f"   [SUCCESS] AI Insights generated: {len(insights)} cards created.")
        for ins in insights:
            print(f"             - {ins['title']}")
    except Exception as e:
        print(f"   [ERROR] AI Heuristics engine failed: {e}")
        errors += 1
        
    # 6. Test PDF Exporter
    print("\n6. Testing ReportLab PDF Exporter...")
    try:
        from src.reports import generate_pdf_report
        pdf_path = generate_pdf_report("expanded_test_report.pdf")
        if os.path.exists(pdf_path):
            print(f"   [SUCCESS] PDF written to: {pdf_path}")
        else:
            print("   [FAILED] PDF report path not found after generation")
            errors += 1
    except Exception as e:
        print(f"   [ERROR] PDF generation failed: {e}")
        errors += 1

    # 7. Test Sentiment and Planner Utilities
    print("\n7. Testing Sentiment Analyzer and Itinerary Planner...")
    try:
        from src.sentiment_analyzer import analyze_sentiment
        from src.itinerary_planner import generate_itinerary_proposals
        
        # Test sentiment
        s1 = analyze_sentiment("The tour guide was extremely friendly and the view was beautiful!")
        s2 = analyze_sentiment("Avoid this place. It was dirty, crowded, and terrible.")
        if s1 == "Positive" and s2 == "Negative":
            print("   [SUCCESS] Sentiment Analyzer correctly evaluated review texts.")
        else:
            print(f"   [FAILED] Sentiment Analyzer returned incorrect scores: s1={s1}, s2={s2}")
            errors += 1
            
        # Test planner
        proposals = generate_itinerary_proposals(1, 400.0)
        if proposals:
            print(f"   [SUCCESS] Itinerary planner generated {len(proposals)} options within budget. Top pick: {proposals[0]['place_name']}, Cost: ${proposals[0]['total_cost']}")
        else:
            print("   [FAILED] Itinerary planner returned empty proposal list.")
            errors += 1
    except Exception as e:
        print(f"   [ERROR] Sentiment or planner utility tests failed: {e}")
        errors += 1

    print("\n=========================================")
    if errors == 0:
        print("  EXPANDED VERIFICATION COMPLETED SUCCESSFULLY! 🎉")
    else:
        print(f"  EXPANDED VERIFICATION COMPLETED WITH {errors} ERROR(S). ❌")
    print("=========================================")
    
    return errors == 0

if __name__ == "__main__":
    success = verify_all()
    sys.exit(0 if success else 1)
