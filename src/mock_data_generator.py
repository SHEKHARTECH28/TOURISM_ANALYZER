import random
from datetime import datetime, timedelta
from faker import Faker
from src.db_manager import get_db_connection, init_db, clear_db

# Predefined cities and places for seeding (Expanded Global Dataset)
SEED_CITIES = [
    {"name": "Paris", "country": "France", "population": 2161000, "climate": "Temperate", "description": "The capital of France, known for fashion, art, gastronomy, and the iconic Eiffel Tower."},
    {"name": "Tokyo", "country": "Japan", "population": 13960000, "climate": "Subtropical", "description": "A bustling metropolis combining ultramodern skyscrapers with historic temples and shrines."},
    {"name": "New York", "country": "USA", "population": 8336000, "climate": "Humid Continental", "description": "A major global hub of finance, culture, art, and home to landmark skyscrapers."},
    {"name": "Rome", "country": "Italy", "population": 2873000, "climate": "Mediterranean", "description": "The historic capital of Italy, renowned for its ancient ruins, Vatican City, and rich history."},
    {"name": "Cairo", "country": "Egypt", "population": 9500000, "climate": "Desert", "description": "Egypt's sprawling capital, set on the Nile River, famous for the Pyramids and ancient history."},
    {"name": "Sydney", "country": "Australia", "population": 5312000, "climate": "Temperate", "description": "A beautiful coastal city known for the iconic Opera House, Harbour Bridge, and sandy beaches."},
    {"name": "London", "country": "UK", "population": 8982000, "climate": "Temperate Marine", "description": "The historic capital of the UK, famous for Big Ben, royal palaces, and rich cultural museums."},
    {"name": "Rio de Janeiro", "country": "Brazil", "population": 6748000, "climate": "Tropical", "description": "A vibrant seaside city famous for Copacabana beach, Christ the Redeemer, and Carnival."},
    {"name": "Kyoto", "country": "Japan", "population": 1475000, "climate": "Subtropical", "description": "A historic city famous for its thousands of classical Buddhist temples, gardens, and traditional wooden houses."},
    {"name": "Cape Town", "country": "South Africa", "population": 4618000, "climate": "Mediterranean", "description": "A port city on South Africa's southwest coast, known for the Table Mountain and ocean vistas."},
    {"name": "Barcelona", "country": "Spain", "population": 1620000, "climate": "Mediterranean", "description": "The cosmopolitan capital of Spain's Catalonia region, celebrated for Gaudí art and beaches."},
    {"name": "Dubai", "country": "UAE", "population": 3331000, "climate": "Desert", "description": "A city known for luxury shopping, ultramodern architecture, and a lively desert safari scene."},
    
    # New World Cities
    {"name": "Mumbai", "country": "India", "population": 12440000, "climate": "Tropical Wet and Dry", "description": "A densely populated city on India’s west coast, a financial hub and home to the Bollywood industry."},
    {"name": "Beijing", "country": "China", "population": 21540000, "climate": "Monsoon Continental", "description": "China’s massive capital, with a history spanning 3 millennia, famous for the Great Wall."},
    {"name": "Toronto", "country": "Canada", "population": 2930000, "climate": "Semi-continental", "description": "Canada's largest city, a dynamic metropolis with a core of soaring skyscrapers, including CN Tower."},
    {"name": "San Francisco", "country": "USA", "population": 8739000, "climate": "Mediterranean", "description": "A cultural and financial center in California, famous for the Golden Gate Bridge and cable cars."},
    {"name": "Istanbul", "country": "Turkey", "population": 15460000, "climate": "Transitional Mediterranean", "description": "A historic city straddling Europe and Asia across the Bosphorus Strait, home to Hagia Sophia."},
    {"name": "Agra", "country": "India", "population": 1580000, "climate": "Semiarid", "description": "A city in northern India’s Uttar Pradesh state, home to the iconic Taj Mahal monument."},
    {"name": "Cusco", "country": "Peru", "population": 428000, "climate": "Subtropical Highland", "description": "A city in the Peruvian Andes, once capital of the Inca Empire, gateway to Machu Picchu."},
    {"name": "Athens", "country": "Greece", "population": 664000, "climate": "Hot-summer Mediterranean", "description": "The capital of Greece, heart of Ancient Greece, dominated by 5th-century BC landmarks."},
    {"name": "Reykjavik", "country": "Iceland", "population": 131000, "climate": "Subpolar Oceanic", "description": "The capital of Iceland, known for its geysers, Blue Lagoon, and dramatic volcanic landscapes."},
    {"name": "Bangkok", "country": "Thailand", "population": 8280000, "climate": "Tropical Savanna", "description": "Thailand’s capital, known for ornate shrines and vibrant street life, set on the Chao Phraya River."},
    {"name": "Singapore", "country": "Singapore", "population": 5685000, "climate": "Tropical Rainforest", "description": "A global financial center and city-state in Southeast Asia, famous for its futurist gardens."}
]

SEED_PLACES = [
    # Paris
    {"city": "Paris", "name": "Eiffel Tower", "category": "Historical", "entry_fee": 28.00, "rating": 4.8, "description": "An iconic iron lattice tower on the Champ de Mars, symbol of France."},
    {"city": "Paris", "name": "Louvre Museum", "category": "Historical", "entry_fee": 22.00, "rating": 4.7, "description": "The world's largest art museum and a historic monument in Paris."},
    {"city": "Paris", "name": "Disneyland Paris", "category": "Entertainment", "entry_fee": 89.00, "rating": 4.6, "description": "A magical entertainment resort with theme parks, dining, and shops."},
    
    # Tokyo
    {"city": "Tokyo", "name": "Mount Fuji", "category": "Nature", "entry_fee": 0.00, "rating": 4.9, "description": "Japan's tallest and most sacred active volcano, offering stunning views."},
    {"city": "Tokyo", "name": "Senso-ji Temple", "category": "Historical", "entry_fee": 0.00, "rating": 4.7, "description": "Tokyo's oldest and one of its most significant Buddhist temples."},
    {"city": "Tokyo", "name": "Shibuya Crossing", "category": "Shopping", "entry_fee": 0.00, "rating": 4.5, "description": "The world's busiest pedestrian crossing, surrounded by shopping hubs."},
    
    # New York
    {"city": "New York", "name": "Statue of Liberty", "category": "Historical", "entry_fee": 25.00, "rating": 4.7, "description": "A colossal neoclassical sculpture on Liberty Island in New York Harbor."},
    {"city": "New York", "name": "Central Park", "category": "Nature", "entry_fee": 0.00, "rating": 4.8, "description": "A large public urban park in Manhattan, containing lakes, trails, and zoos."},
    {"city": "New York", "name": "Broadway Theatre", "category": "Entertainment", "entry_fee": 120.00, "rating": 4.9, "description": "The center of American commercial theatre performance, famous worldwide."},

    # Rome
    {"city": "Rome", "name": "Colosseum", "category": "Historical", "entry_fee": 18.00, "rating": 4.8, "description": "An ancient oval amphitheatre in the centre of the city of Rome."},
    {"city": "Rome", "name": "Vatican Museums", "category": "Historical", "entry_fee": 20.00, "rating": 4.7, "description": "The public museums of Vatican City, displaying works from the immense collection of the Popes."},
    {"city": "Rome", "name": "Trevi Fountain", "category": "Historical", "entry_fee": 0.00, "rating": 4.6, "description": "An iconic baroque fountain in Rome, famous for coin-throwing traditions."},

    # Cairo
    {"city": "Cairo", "name": "Pyramids of Giza", "category": "Historical", "entry_fee": 15.00, "rating": 4.9, "description": "Ancient pyramids on the Giza plateau, one of the Seven Wonders of the Ancient World."},
    {"city": "Cairo", "name": "Khan el-Khalili", "category": "Shopping", "entry_fee": 0.00, "rating": 4.4, "description": "A famous bazaar and souq in the historic center of Cairo."},
    {"city": "Cairo", "name": "Egyptian Museum", "category": "Historical", "entry_fee": 12.00, "rating": 4.6, "description": "Home to the world's most extensive collection of ancient Egyptian antiquities."},

    # Sydney
    {"city": "Sydney", "name": "Sydney Opera House", "category": "Entertainment", "entry_fee": 35.00, "rating": 4.8, "description": "A multi-venue performing arts centre and a masterpiece of modern architecture."},
    {"city": "Sydney", "name": "Bondi Beach", "category": "Nature", "entry_fee": 0.00, "rating": 4.7, "description": "A world-famous white-sand beach, popular for surfing and sunbathing."},
    {"city": "Sydney", "name": "Sydney Harbour Bridge Climb", "category": "Adventure", "entry_fee": 150.00, "rating": 4.9, "description": "An adventurous guided climb to the top of Sydney's iconic bridge."},

    # London
    {"city": "London", "name": "British Museum", "category": "Historical", "entry_fee": 0.00, "rating": 4.8, "description": "A museum dedicated to human history, art, and culture, with free entry."},
    {"city": "London", "name": "London Eye", "category": "Entertainment", "entry_fee": 40.00, "rating": 4.6, "description": "A giant Ferris wheel on the South Bank of the River Thames."},
    {"city": "London", "name": "Tower of London", "category": "Historical", "entry_fee": 33.00, "rating": 4.7, "description": "A historic castle on the north bank of the River Thames, home of Crown Jewels."},

    # Rio de Janeiro
    {"city": "Rio de Janeiro", "name": "Christ the Redeemer", "category": "Historical", "entry_fee": 15.00, "rating": 4.8, "description": "An Art Deco statue of Jesus Christ overlooking Rio from Corcovado mountain."},
    {"city": "Rio de Janeiro", "name": "Copacabana Beach", "category": "Nature", "entry_fee": 0.00, "rating": 4.6, "description": "A vibrant crescent-shaped beach lined with hotels, bars, and cafes."},
    {"city": "Rio de Janeiro", "name": "Sugarloaf Mountain Cable Car", "category": "Adventure", "entry_fee": 30.00, "rating": 4.8, "description": "A scenic cable car ride offering panoramic views of Rio de Janeiro and Guanabara Bay."},

    # Kyoto
    {"city": "Kyoto", "name": "Kinkaku-ji (Golden Pavilion)", "category": "Historical", "entry_fee": 4.00, "rating": 4.8, "description": "A Zen Buddhist temple in Kyoto, whose top two floors are completely covered in gold leaf."},
    {"city": "Kyoto", "name": "Fushimi Inari-taisha Shrine", "category": "Historical", "entry_fee": 0.00, "rating": 4.9, "description": "An important Shinto shrine famous for its thousands of vermilion torii gates paths."},

    # Cape Town
    {"city": "Cape Town", "name": "Table Mountain Cableway", "category": "Adventure", "entry_fee": 22.00, "rating": 4.9, "description": "A cable car ride to the flat top of Table Mountain, overlooking Cape Town."},
    {"city": "Cape Town", "name": "Robben Island Museum", "category": "Historical", "entry_fee": 30.00, "rating": 4.6, "description": "The historic prison island where Nelson Mandela was incarcerated for 18 years."},

    # Barcelona
    {"city": "Barcelona", "name": "Sagrada Família", "category": "Historical", "entry_fee": 26.00, "rating": 4.9, "description": "A large unfinished Roman Catholic minor basilica designed by Antoni Gaudí."},
    {"city": "Barcelona", "name": "Park Güell", "category": "Nature", "entry_fee": 10.00, "rating": 4.7, "description": "A beautiful park system composed of gardens and architectonic elements designed by Gaudí."},

    # Dubai
    {"city": "Dubai", "name": "Burj Khalifa Observation Deck", "category": "Entertainment", "entry_fee": 45.00, "rating": 4.8, "description": "The tallest building in the world, featuring observation decks with panoramic views."},
    {"city": "Dubai", "name": "Desert Safari Tour", "category": "Adventure", "entry_fee": 55.00, "rating": 4.7, "description": "A popular excursion featuring dune bashing, camel rides, and traditional dinner shows."},

    # Mumbai
    {"city": "Mumbai", "name": "Gateway of India", "category": "Historical", "entry_fee": 0.00, "rating": 4.7, "description": "An arch monument built in the early twentieth century in the city of Mumbai."},
    {"city": "Mumbai", "name": "Elephanta Caves", "category": "Historical", "entry_fee": 8.00, "rating": 4.5, "description": "A collection of cave temples predominantly dedicated to the Hindu god Shiva on Elephanta Island."},

    # Beijing
    {"city": "Beijing", "name": "Great Wall of China (Mutianyu)", "category": "Historical", "entry_fee": 9.00, "rating": 4.9, "description": "One of the best-preserved parts of the Great Wall, surrounded by woodland landscapes."},
    {"city": "Beijing", "name": "Forbidden City", "category": "Historical", "entry_fee": 10.00, "rating": 4.8, "description": "A palace complex in central Beijing, serving as the imperial palace for 500 years."},

    # Toronto
    {"city": "Toronto", "name": "CN Tower", "category": "Entertainment", "entry_fee": 32.00, "rating": 4.7, "description": "A signature icon of Toronto's skyline, serving as a telecommunication tower and observation hub."},

    # San Francisco
    {"city": "San Francisco", "name": "Golden Gate Bridge", "category": "Nature", "entry_fee": 0.00, "rating": 4.9, "description": "A world-famous suspension bridge spanning the Golden Gate strait between San Francisco and Marin County."},
    {"city": "San Francisco", "name": "Alcatraz Island", "category": "Historical", "entry_fee": 41.00, "rating": 4.7, "description": "A historic former federal prison island set in the cold waters of San Francisco Bay."},

    # Istanbul
    {"city": "Istanbul", "name": "Hagia Sophia", "category": "Historical", "entry_fee": 25.00, "rating": 4.9, "description": "An iconic monument of Byzantine architecture, originally a church, then a mosque."},
    {"city": "Istanbul", "name": "Grand Bazaar", "category": "Shopping", "entry_fee": 0.00, "rating": 4.4, "description": "One of the largest and oldest covered markets in the world, with over 61 covered streets."},

    # Agra
    {"city": "Agra", "name": "Taj Mahal", "category": "Historical", "entry_fee": 15.00, "rating": 4.9, "description": "An ivory-white marble mausoleum on the south bank of the Yamuna river, a symbol of eternal love."},

    # Cusco
    {"city": "Cusco", "name": "Machu Picchu Sanctuary", "category": "Historical", "entry_fee": 45.00, "rating": 4.9, "description": "An Incan citadel set high in the Andes Mountains in Peru, built in the 15th century."},

    # Athens
    {"city": "Athens", "name": "Acropolis and Parthenon", "category": "Historical", "entry_fee": 20.00, "rating": 4.9, "description": "An ancient citadel located on a rocky outcrop containing the Parthenon temple."},

    # Reykjavik
    {"city": "Reykjavik", "name": "Blue Lagoon Spa", "category": "Nature", "entry_fee": 65.00, "rating": 4.7, "description": "A geothermal spa in southwestern Iceland, renowned for its mineral-rich milky blue waters."},

    # Bangkok
    {"city": "Bangkok", "name": "Grand Palace Bangkok", "category": "Historical", "entry_fee": 14.00, "rating": 4.8, "description": "A complex of official buildings serving as the official residence of the Kings of Siam since 1782."},
    {"city": "Bangkok", "name": "Wat Arun (Temple of Dawn)", "category": "Historical", "entry_fee": 3.00, "rating": 4.7, "description": "A Buddhist temple on the west bank of the Chao Phraya River, known for its porcelain spires."},

    # Singapore
    {"city": "Singapore", "name": "Marina Bay Sands SkyPark", "category": "Entertainment", "entry_fee": 26.00, "rating": 4.8, "description": "A massive rooftop deck offering panoramic views of Singapore's harbor and skyline."},
    {"city": "Singapore", "name": "Gardens by the Bay", "category": "Nature", "entry_fee": 20.00, "rating": 4.9, "description": "A futuristic park featuring Supertree structures, high conservatories, and biodomes."}
]

def generate_mock_data(num_tourists=150, num_bookings=800):
    """Seed baseline tables and generate fake tourists and bookings."""
    clear_db()
    init_db()

    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Insert Cities
    city_ids = {}
    for c in SEED_CITIES:
        cursor.execute(
            "INSERT INTO cities (name, country, description, population, climate) VALUES (?, ?, ?, ?, ?);",
            (c["name"], c["country"], c["description"], c["population"], c["climate"])
        )
        city_ids[c["name"]] = cursor.lastrowid

    # 2. Insert Places
    place_ids = []
    place_costs = {}
    for p in SEED_PLACES:
        city_id = city_ids[p["city"]]
        cursor.execute(
            "INSERT INTO places (city_id, name, description, category, entry_fee, rating) VALUES (?, ?, ?, ?, ?, ?);",
            (city_id, p["name"], p["description"], p["category"], p["entry_fee"], p["rating"])
        )
        pid = cursor.lastrowid
        place_ids.append(pid)
        place_costs[pid] = p["entry_fee"]

    # 3. Generate Tourists
    fake = Faker()
    tourist_ids = []
    tourist_countries = [
        "USA", "Germany", "UK", "Canada", "Australia", 
        "India", "Japan", "Brazil", "France", "China", 
        "South Africa", "Mexico", "Spain", "Italy", "UAE",
        "Singapore", "Iceland", "Thailand", "Peru", "Greece"
    ]
    
    for _ in range(num_tourists):
        name = fake.name()
        age = random.randint(18, 75)
        gender = random.choice(["Male", "Female", "Other"])
        country = random.choice(tourist_countries)
        
        cursor.execute(
            "INSERT INTO tourists (name, age, gender, country) VALUES (?, ?, ?, ?);",
            (name, age, gender, country)
        )
        tourist_ids.append(cursor.lastrowid)

    # 4. Generate Bookings
    base_date = datetime.now()
    accommodations = ["Hotel", "Hostel", "Resort", "None"]
    accom_weights = [0.45, 0.20, 0.15, 0.20]
    transports = ["Flight", "Train", "Rental Car", "None"]
    trans_weights = [0.35, 0.25, 0.25, 0.15]
    
    for _ in range(num_bookings):
        tourist_id = random.choice(tourist_ids)
        place_id = random.choice(place_ids)
        
        days_ago = random.randint(0, 365)
        booking_dt = base_date - timedelta(days=days_ago)
        visit_dt = booking_dt + timedelta(days=random.randint(1, 30))
        
        booking_date_str = booking_dt.strftime("%Y-%m-%d")
        visit_date_str = visit_dt.strftime("%Y-%m-%d")
        
        entry_fee = place_costs[place_id]
        if entry_fee == 0:
            cost = random.uniform(10.0, 45.0)
        else:
            cost = entry_fee + random.uniform(15.0, 60.0)
        
        cost = round(cost, 2)
        
        if visit_dt > base_date:
            status = random.choice(["Confirmed", "Confirmed", "Cancelled"])
        else:
            status = random.choice(["Completed", "Completed", "Completed", "Completed", "Confirmed", "Cancelled"])
            
        accommodation_choice = random.choices(accommodations, weights=accom_weights)[0]
        transport_choice = random.choices(transports, weights=trans_weights)[0]
        
        cursor.execute("""
            INSERT INTO bookings (tourist_id, place_id, booking_date, visit_date, cost, status, accommodation, transport) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, (tourist_id, place_id, booking_date_str, visit_date_str, cost, status, accommodation_choice, transport_choice))

    # --- Seed Reviews for Completed Bookings ---
    cursor.execute("SELECT tourist_id, place_id, visit_date FROM bookings WHERE status = 'Completed';")
    completed_bookings = cursor.fetchall()
    
    from src.sentiment_analyzer import analyze_sentiment
    
    POSITIVE_REVIEWS = [
        "Absolutely amazing! Had a wonderful time exploring this beautiful location.",
        "Very clean, friendly guides, and perfect views. Highly recommend visiting!",
        "A fantastic experience. Enjoyed every single minute. Worth every penny!",
        "Breathtaking scenery and historic charm. An absolute must-see!",
        "Superb organization. Extremely pleasant and enjoyable visit.",
        "Loved the atmosphere here. Truly an incredible place with great heritage!"
    ]

    NEGATIVE_REVIEWS = [
        "Very disappointed. It was way too crowded and expensive.",
        "Rude staff and dirty facilities. Waste of time and money.",
        "Awful experience. Overpriced tickets and extremely slow queues.",
        "Terrible service. Highly recommend you avoid this place.",
        "Noisy and overrated. Hate how commercialized it has become.",
        "Worst experience of the trip. The place is in poor condition."
    ]

    NEUTRAL_REVIEWS = [
        "It was okay. Nice views but a bit overpriced.",
        "A decent place to visit once. Good but not mind-blowing.",
        "Interesting history but crowded. Average experience overall.",
        "Not bad, but facilities could be cleaner and entry fee is high.",
        "Decent service, though nothing extraordinary.",
        "Okay destination, but didn't live up to the massive hype."
    ]
    
    review_templates = {
        5: POSITIVE_REVIEWS,
        4: POSITIVE_REVIEWS,
        3: NEUTRAL_REVIEWS,
        2: NEGATIVE_REVIEWS,
        1: NEGATIVE_REVIEWS
    }
    
    seeded_reviews = 0
    for b in completed_bookings:
        # 40% chance of leaving a review
        if random.random() < 0.4:
            tourist_id = b["tourist_id"]
            place_id = b["place_id"]
            visit_date = b["visit_date"]
            
            # Fetch the attraction rating to align review rating
            cursor.execute("SELECT rating FROM places WHERE id = ?;", (place_id,))
            place_row = cursor.fetchone()
            place_rating = place_row["rating"] if place_row else 4.0
            
            approx_rating = int(round(place_rating))
            rating = random.choice([approx_rating - 1, approx_rating, approx_rating + 1])
            rating = max(1, min(5, rating))
            
            text = random.choice(review_templates[rating])
            sentiment = analyze_sentiment(text)
            
            cursor.execute("""
                INSERT INTO reviews (tourist_id, place_id, rating, review_text, sentiment, created_at)
                VALUES (?, ?, ?, ?, ?, ?);
            """, (tourist_id, place_id, rating, text, sentiment, visit_date))
            seeded_reviews += 1

    conn.commit()
    conn.close()
    print(f"Database seeded successfully with {len(SEED_CITIES)} cities, {len(SEED_PLACES)} places, {num_tourists} tourists, {num_bookings} bookings, and {seeded_reviews} reviews.")

if __name__ == "__main__":
    generate_mock_data()
