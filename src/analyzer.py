import sqlite3
from src.db_manager import get_db_connection

def build_filter_clause(category_filter=None, country_filter=None):
    """Utility to build dynamic SQL filter conditions based on user selection."""
    clauses = []
    params = []
    if category_filter and category_filter != "All":
        clauses.append("p.category = ?")
        params.append(category_filter)
    if country_filter and country_filter != "All":
        clauses.append("t.country = ?")
        params.append(country_filter)
    
    clause_str = " AND ".join(clauses)
    if clause_str:
        return f" AND {clause_str}", params
    return "", []

def get_kpi_metrics(category_filter=None, country_filter=None):
    """Retrieve key metrics with optional filtering."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    filter_clause, params = build_filter_clause(category_filter, country_filter)
    
    # 1. Total Bookings (excluding Cancelled)
    query = f"""
        SELECT COUNT(b.id) 
        FROM bookings b
        JOIN places p ON b.place_id = p.id
        JOIN tourists t ON b.tourist_id = t.id
        WHERE b.status != 'Cancelled' {filter_clause};
    """
    cursor.execute(query, params)
    total_bookings = cursor.fetchone()[0] or 0
    
    # 2. Total Revenue
    query = f"""
        SELECT SUM(b.cost) 
        FROM bookings b
        JOIN places p ON b.place_id = p.id
        JOIN tourists t ON b.tourist_id = t.id
        WHERE b.status != 'Cancelled' {filter_clause};
    """
    cursor.execute(query, params)
    total_revenue = cursor.fetchone()[0] or 0.0
    
    # 3. Average Rating of tourist attractions
    # Note: filter by country requires join on bookings/tourists, which alters avg rating meaning slightly (visitor ratings)
    if country_filter and country_filter != "All":
        query = f"""
            SELECT AVG(p.rating) 
            FROM places p
            JOIN bookings b ON b.place_id = p.id
            JOIN tourists t ON b.tourist_id = t.id
            WHERE 1=1 {filter_clause};
        """
    else:
        # Simple average if no tourist filter
        simple_clause = " WHERE category = ?" if (category_filter and category_filter != "All") else ""
        simple_params = [category_filter] if (category_filter and category_filter != "All") else []
        query = f"SELECT AVG(rating) FROM places {simple_clause};"
        params = simple_params
        
    cursor.execute(query, params)
    avg_rating = cursor.fetchone()[0] or 0.0
    
    # 4. Total Cities
    if category_filter and category_filter != "All":
        cursor.execute("SELECT COUNT(DISTINCT city_id) FROM places WHERE category = ?;", (category_filter,))
    else:
        cursor.execute("SELECT COUNT(*) FROM cities;")
    total_cities = cursor.fetchone()[0] or 0
    
    # 5. Total Unique Tourists
    query = f"""
        SELECT COUNT(DISTINCT t.id) 
        FROM tourists t
        LEFT JOIN bookings b ON b.tourist_id = t.id
        LEFT JOIN places p ON b.place_id = p.id
        WHERE 1=1 {filter_clause};
    """
    cursor.execute(query, params)
    total_tourists = cursor.fetchone()[0] or 0
    
    conn.close()
    
    return {
        "total_bookings": total_bookings,
        "total_revenue": round(total_revenue, 2),
        "avg_rating": round(avg_rating, 2),
        "total_cities": total_cities,
        "total_tourists": total_tourists
    }

def get_revenue_by_city(category_filter=None, country_filter=None):
    """Get total booking revenue grouped by city name, with filters."""
    conn = get_db_connection()
    cursor = conn.cursor()
    filter_clause, params = build_filter_clause(category_filter, country_filter)
    
    query = f"""
        SELECT c.name as city_name, SUM(b.cost) as total_revenue, COUNT(b.id) as booking_count
        FROM bookings b
        JOIN places p ON b.place_id = p.id
        JOIN cities c ON p.city_id = c.id
        JOIN tourists t ON b.tourist_id = t.id
        WHERE b.status != 'Cancelled' {filter_clause}
        GROUP BY c.name
        ORDER BY total_revenue DESC;
    """
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [{"city": row["city_name"], "revenue": round(row["total_revenue"], 2), "bookings": row["booking_count"]} for row in rows]

def get_revenue_by_category(category_filter=None, country_filter=None):
    """Get total booking revenue grouped by attraction category, with filters."""
    conn = get_db_connection()
    cursor = conn.cursor()
    filter_clause, params = build_filter_clause(category_filter, country_filter)
    
    query = f"""
        SELECT p.category, SUM(b.cost) as total_revenue, COUNT(b.id) as booking_count
        FROM bookings b
        JOIN places p ON b.place_id = p.id
        JOIN tourists t ON b.tourist_id = t.id
        WHERE b.status != 'Cancelled' {filter_clause}
        GROUP BY p.category
        ORDER BY total_revenue DESC;
    """
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [{"category": row["category"], "revenue": round(row["total_revenue"], 2), "bookings": row["booking_count"]} for row in rows]

def get_popular_places(limit=5, category_filter=None, country_filter=None):
    """Get most visited tourist attractions with filters."""
    conn = get_db_connection()
    cursor = conn.cursor()
    filter_clause, params = build_filter_clause(category_filter, country_filter)
    
    query = f"""
        SELECT p.name as place_name, c.name as city_name, p.category, COUNT(b.id) as bookings, SUM(b.cost) as revenue, p.rating
        FROM bookings b
        JOIN places p ON b.place_id = p.id
        JOIN cities c ON p.city_id = c.id
        JOIN tourists t ON b.tourist_id = t.id
        WHERE b.status != 'Cancelled' {filter_clause}
        GROUP BY p.id
        ORDER BY bookings DESC
        LIMIT ?;
    """
    cursor.execute(query, params + [limit])
    rows = cursor.fetchall()
    conn.close()
    return [{
        "place": row["place_name"],
        "city": row["city_name"],
        "category": row["category"],
        "bookings": row["bookings"],
        "revenue": round(row["revenue"], 2),
        "rating": row["rating"]
    } for row in rows]

def get_tourist_demographics(category_filter=None, country_filter=None):
    """Get tourist demographics with filtering."""
    conn = get_db_connection()
    cursor = conn.cursor()
    filter_clause, params = build_filter_clause(category_filter, country_filter)
    
    # 1. Age groups (distinct tourists who booked matching sights)
    query = f"""
        SELECT 
            CASE 
                WHEN t.age BETWEEN 18 AND 25 THEN '18-25'
                WHEN t.age BETWEEN 26 AND 35 THEN '26-35'
                WHEN t.age BETWEEN 36 AND 50 THEN '36-50'
                WHEN age BETWEEN 51 AND 65 THEN '51-65'
                ELSE '66+'
            END as age_group,
            COUNT(DISTINCT t.id) as count
        FROM tourists t
        JOIN bookings b ON b.tourist_id = t.id
        JOIN places p ON b.place_id = p.id
        WHERE b.status != 'Cancelled' {filter_clause}
        GROUP BY age_group
        ORDER BY age_group;
    """
    cursor.execute(query, params)
    age_rows = cursor.fetchall()
    age_dist = {row["age_group"]: row["count"] for row in age_rows}
    for g in ['18-25', '26-35', '36-50', '51-65', '66+']:
        age_dist.setdefault(g, 0)

    # 2. Gender ratio
    query = f"""
        SELECT t.gender, COUNT(DISTINCT t.id) as count 
        FROM tourists t
        JOIN bookings b ON b.tourist_id = t.id
        JOIN places p ON b.place_id = p.id
        WHERE b.status != 'Cancelled' {filter_clause}
        GROUP BY t.gender;
    """
    cursor.execute(query, params)
    gender_rows = cursor.fetchall()
    gender_ratio = {row["gender"]: row["count"] for row in gender_rows}
    for g in ['Male', 'Female', 'Other']:
        gender_ratio.setdefault(g, 0)
        
    # 3. Top countries
    query = f"""
        SELECT t.country, COUNT(DISTINCT t.id) as count 
        FROM tourists t
        JOIN bookings b ON b.tourist_id = t.id
        JOIN places p ON b.place_id = p.id
        WHERE b.status != 'Cancelled' {filter_clause}
        GROUP BY t.country 
        ORDER BY count DESC 
        LIMIT 8;
    """
    cursor.execute(query, params)
    country_rows = cursor.fetchall()
    countries = [{"country": row["country"], "count": row["count"]} for row in country_rows]
    
    conn.close()
    
    return {
        "age_distribution": age_dist,
        "gender_ratio": gender_ratio,
        "top_countries": countries
    }

def get_monthly_booking_trends(category_filter=None, country_filter=None):
    """Get bookings count and revenue grouped by month, with filters."""
    conn = get_db_connection()
    cursor = conn.cursor()
    filter_clause, params = build_filter_clause(category_filter, country_filter)
    
    query = f"""
        SELECT SUBSTR(b.booking_date, 1, 7) as year_month, COUNT(b.id) as booking_count, SUM(b.cost) as total_revenue
        FROM bookings b
        JOIN places p ON b.place_id = p.id
        JOIN tourists t ON b.tourist_id = t.id
        WHERE b.status != 'Cancelled' {filter_clause}
        GROUP BY year_month
        ORDER BY year_month ASC;
    """
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [{
        "month": row["year_month"],
        "bookings": row["booking_count"],
        "revenue": round(row["total_revenue"], 2)
    } for row in rows]

# --- Newly Added Metrics Queries ---

def get_accommodation_stats(category_filter=None, country_filter=None):
    """Get totals grouped by Accommodation choice."""
    conn = get_db_connection()
    cursor = conn.cursor()
    filter_clause, params = build_filter_clause(category_filter, country_filter)
    
    query = f"""
        SELECT b.accommodation, COUNT(b.id) as count, SUM(b.cost) as revenue
        FROM bookings b
        JOIN places p ON b.place_id = p.id
        JOIN tourists t ON b.tourist_id = t.id
        WHERE b.status != 'Cancelled' {filter_clause}
        GROUP BY b.accommodation
        ORDER BY count DESC;
    """
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [{"type": row["accommodation"], "count": row["count"], "revenue": round(row["revenue"] or 0, 2)} for row in rows]

def get_transport_stats(category_filter=None, country_filter=None):
    """Get totals grouped by Transport selection."""
    conn = get_db_connection()
    cursor = conn.cursor()
    filter_clause, params = build_filter_clause(category_filter, country_filter)
    
    query = f"""
        SELECT b.transport, COUNT(b.id) as count, SUM(b.cost) as revenue
        FROM bookings b
        JOIN places p ON b.place_id = p.id
        JOIN tourists t ON b.tourist_id = t.id
        WHERE b.status != 'Cancelled' {filter_clause}
        GROUP BY b.transport
        ORDER BY count DESC;
    """
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [{"type": row["transport"], "count": row["count"], "revenue": round(row["revenue"] or 0, 2)} for row in rows]

def get_predictions(trends_data, months_ahead=3):
    """
    Applies a simple moving average algorithm to forecast future monthly bookings and revenues.
    Returns forecasted trend dictionaries.
    """
    if len(trends_data) < 3:
        return [] # Too little data to forecast
        
    # Calculate simple average of last 3 months
    last_3 = trends_data[-3:]
    avg_bookings = sum(m["bookings"] for m in last_3) / 3
    avg_rev = sum(m["revenue"] for m in last_3) / 3
    
    # Parse last date to extrapolate future months
    last_month_str = trends_data[-1]["month"]
    year, month = map(int, last_month_str.split("-"))
    
    predictions = []
    for i in range(1, months_ahead + 1):
        month += 1
        if month > 12:
            month = 1
            year += 1
        next_month_str = f"{year}-{month:02d}"
        
        predictions.append({
            "month": next_month_str,
            "bookings": round(avg_bookings),
            "revenue": round(avg_rev, 2),
            "is_forecast": True
        })
        
    return predictions

def get_sentiment_stats(category_filter=None, country_filter=None):
    """Get count of reviews grouped by sentiment, with filters."""
    conn = get_db_connection()
    cursor = conn.cursor()
    filter_clause, params = build_filter_clause(category_filter, country_filter)
    
    query = f"""
        SELECT r.sentiment, COUNT(r.id) as count
        FROM reviews r
        JOIN places p ON r.place_id = p.id
        JOIN tourists t ON r.tourist_id = t.id
        WHERE 1=1 {filter_clause}
        GROUP BY r.sentiment;
    """
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    stats = {"Positive": 0, "Neutral": 0, "Negative": 0}
    for row in rows:
        stats[row["sentiment"]] = row["count"]
    return stats

def get_recent_reviews(limit=15):
    """Retrieve the latest tourist reviews with place and tourist details."""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
        SELECT r.id, t.name as tourist_name, t.country as tourist_country, 
               p.name as place_name, c.name as city_name, r.rating, 
               r.review_text, r.sentiment, r.created_at
        FROM reviews r
        JOIN tourists t ON r.tourist_id = t.id
        JOIN places p ON r.place_id = p.id
        JOIN cities c ON p.city_id = c.id
        ORDER BY r.created_at DESC, r.id DESC
        LIMIT ?;
    """
    cursor.execute(query, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [{
        "id": row["id"],
        "tourist_name": row["tourist_name"],
        "tourist_country": row["tourist_country"],
        "place_name": row["place_name"],
        "city_name": row["city_name"],
        "rating": row["rating"],
        "review_text": row["review_text"],
        "sentiment": row["sentiment"],
        "created_at": row["created_at"]
    } for row in rows]

