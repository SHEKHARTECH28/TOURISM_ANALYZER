from src.db_manager import get_db_connection

ACCOMMODATION_RATES = {
    'Hotel': 80.0,
    'Hostel': 30.0,
    'Resort': 150.0,
    'None': 0.0
}

TRANSPORT_RATES = {
    'Flight': 250.0,
    'Train': 60.0,
    'Rental Car': 75.0,
    'None': 0.0
}

def generate_itinerary_proposals(city_id, max_budget):
    """
    Find combinations of places, accommodation, and transport in a city 
    that fit within max_budget, prioritizing highly rated attractions.
    Returns: List of structured itinerary suggestions (up to 5).
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get city info
    cursor.execute("SELECT name, country FROM cities WHERE id = ?;", (city_id,))
    city_row = cursor.fetchone()
    if not city_row:
        conn.close()
        return []
    
    city_name = city_row["name"]
    city_country = city_row["country"]
    
    # Fetch places in this city
    cursor.execute("""
        SELECT id, name, category, entry_fee, rating, description 
        FROM places 
        WHERE city_id = ?;
    """, (city_id,))
    places = cursor.fetchall()
    conn.close()
    
    proposals = []
    
    for place in places:
        pid = place["id"]
        pname = place["name"]
        pcat = place["category"]
        pfee = place["entry_fee"]
        prating = place["rating"]
        pdesc = place["description"]
        
        # Try all combinations of accommodation and transport
        for accom, accom_cost in ACCOMMODATION_RATES.items():
            for trans, trans_cost in TRANSPORT_RATES.items():
                total_cost = pfee + accom_cost + trans_cost
                if total_cost <= max_budget:
                    proposals.append({
                        "place_id": pid,
                        "place_name": pname,
                        "category": pcat,
                        "rating": prating,
                        "description": pdesc,
                        "accommodation": accom,
                        "accommodation_cost": accom_cost,
                        "transport": trans,
                        "transport_cost": trans_cost,
                        "entry_fee": pfee,
                        "total_cost": round(total_cost, 2),
                        "city_name": city_name,
                        "city_country": city_country
                    })
                    
    # Sort proposals:
    # 1. Rating of attraction (descending)
    # 2. Total cost (descending, so we maximize budget comfort)
    proposals.sort(key=lambda x: (x["rating"], x["total_cost"]), reverse=True)
    
    return proposals[:5]
