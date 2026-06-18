import os
import sys
import threading
import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta
import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Import our custom models and managers
from src.db_manager import get_db_connection, DB_PATH
from src.mock_data_generator import generate_mock_data
from src.wiki_api import get_wikipedia_summary
from src.weather_api import get_live_weather
from src.analyzer import (
    get_kpi_metrics, get_revenue_by_city, get_revenue_by_category,
    get_popular_places, get_tourist_demographics, get_monthly_booking_trends,
    get_accommodation_stats, get_transport_stats, get_predictions,
    get_sentiment_stats, get_recent_reviews, build_filter_clause
)
from src.ai_insights import generate_ai_insights
from src.reports import generate_pdf_report
from src.sentiment_analyzer import analyze_sentiment
from src.itinerary_planner import generate_itinerary_proposals, ACCOMMODATION_RATES, TRANSPORT_RATES

# Configure CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class TourismAnalyzerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title("Tourism Analytics Dashboard Pro")
        self.geometry("1150x720")
        self.minsize(1050, 680)
        
        # Track selected sidebar tab
        self.current_frame = None
        
        # Grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create UI Panels
        self.create_sidebar()
        
        # Container frame for main pages
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Store individual page frames
        self.frames = {}
        for F in (HomeFrame, SearchFrame, BookingsFrame, ReviewsFrame, ChartsFrame, AIFrame, SettingsFrame):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")
            
        # Default starting view
        self.select_tab("HomeFrame")

    def create_sidebar(self):
        """Create the left navigation panel."""
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(8, weight=1)
        
        # Title Label
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="✈️ Tourism Analyzer", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(25, 25))
        
        # Navigation Buttons
        self.home_btn = ctk.CTkButton(
            self.sidebar_frame, text="🏠 Home Dashboard", 
            fg_color="transparent", text_color=("gray10", "gray90"), 
            hover_color=("gray70", "gray30"), anchor="w",
            command=lambda: self.select_tab("HomeFrame")
        )
        self.home_btn.grid(row=1, column=0, padx=20, pady=5, sticky="ew")
        
        self.bookings_btn = ctk.CTkButton(
            self.sidebar_frame, text="📅 Bookings & Itinerary", 
            fg_color="transparent", text_color=("gray10", "gray90"), 
            hover_color=("gray70", "gray30"), anchor="w",
            command=lambda: self.select_tab("BookingsFrame")
        )
        self.bookings_btn.grid(row=2, column=0, padx=20, pady=5, sticky="ew")
        
        self.reviews_btn = ctk.CTkButton(
            self.sidebar_frame, text="💬 Customer Reviews", 
            fg_color="transparent", text_color=("gray10", "gray90"), 
            hover_color=("gray70", "gray30"), anchor="w",
            command=lambda: self.select_tab("ReviewsFrame")
        )
        self.reviews_btn.grid(row=3, column=0, padx=20, pady=5, sticky="ew")
        
        self.search_btn = ctk.CTkButton(
            self.sidebar_frame, text="🔍 Search & Explore", 
            fg_color="transparent", text_color=("gray10", "gray90"), 
            hover_color=("gray70", "gray30"), anchor="w",
            command=lambda: self.select_tab("SearchFrame")
        )
        self.search_btn.grid(row=4, column=0, padx=20, pady=5, sticky="ew")
        
        self.charts_btn = ctk.CTkButton(
            self.sidebar_frame, text="📊 Charts & Metrics", 
            fg_color="transparent", text_color=("gray10", "gray90"), 
            hover_color=("gray70", "gray30"), anchor="w",
            command=lambda: self.select_tab("ChartsFrame")
        )
        self.charts_btn.grid(row=5, column=0, padx=20, pady=5, sticky="ew")
        
        self.ai_btn = ctk.CTkButton(
            self.sidebar_frame, text="🤖 AI Insights & Reports", 
            fg_color="transparent", text_color=("gray10", "gray90"), 
            hover_color=("gray70", "gray30"), anchor="w",
            command=lambda: self.select_tab("AIFrame")
        )
        self.ai_btn.grid(row=6, column=0, padx=20, pady=5, sticky="ew")
        
        self.settings_btn = ctk.CTkButton(
            self.sidebar_frame, text="⚙️ Settings", 
            fg_color="transparent", text_color=("gray10", "gray90"), 
            hover_color=("gray70", "gray30"), anchor="w",
            command=lambda: self.select_tab("SettingsFrame")
        )
        self.settings_btn.grid(row=7, column=0, padx=20, pady=5, sticky="ew")
        
        # Branding / Version Footer
        self.version_label = ctk.CTkLabel(
            self.sidebar_frame, text="v1.2.0 | Dev Saini", 
            font=ctk.CTkFont(size=10), text_color="gray50"
        )
        self.version_label.grid(row=9, column=0, pady=15)

    def select_tab(self, frame_class_name):
        """Bring target frame to the front and highlight matching sidebar button."""
        buttons = [self.home_btn, self.bookings_btn, self.reviews_btn, self.search_btn, self.charts_btn, self.ai_btn, self.settings_btn]
        for btn in buttons:
            btn.configure(fg_color="transparent")
            
        if frame_class_name == "HomeFrame":
            self.home_btn.configure(fg_color=("gray75", "gray25"))
        elif frame_class_name == "BookingsFrame":
            self.bookings_btn.configure(fg_color=("gray75", "gray25"))
        elif frame_class_name == "ReviewsFrame":
            self.reviews_btn.configure(fg_color=("gray75", "gray25"))
        elif frame_class_name == "SearchFrame":
            self.search_btn.configure(fg_color=("gray75", "gray25"))
        elif frame_class_name == "ChartsFrame":
            self.charts_btn.configure(fg_color=("gray75", "gray25"))
        elif frame_class_name == "AIFrame":
            self.ai_btn.configure(fg_color=("gray75", "gray25"))
        elif frame_class_name == "SettingsFrame":
            self.settings_btn.configure(fg_color=("gray75", "gray25"))
            
        frame = self.frames[frame_class_name]
        frame.tkraise()
        frame.refresh()


# ==========================================
# 1. HOME DASHBOARD FRAME
# ==========================================
class HomeFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Title
        self.title_label = ctk.CTkLabel(
            self, text="Tourism Analytics Dashboard", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(anchor="w", pady=(0, 20))
        
        # Grid of KPI Cards
        self.kpis_container = ctk.CTkFrame(self, fg_color="transparent")
        self.kpis_container.pack(fill="x", pady=5)
        self.kpis_container.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        self.card_rev = self.create_kpi_card(self.kpis_container, "Total Revenue", "$0.00", "#10B981", 0)
        self.card_book = self.create_kpi_card(self.kpis_container, "Total Bookings", "0", "#3B82F6", 1)
        self.card_rating = self.create_kpi_card(self.kpis_container, "Average Rating", "0.0 ★", "#F59E0B", 2)
        self.card_cities = self.create_kpi_card(self.kpis_container, "Active Cities", "0", "#8B5CF6", 3)
        
        # Split Bottom Section
        self.bottom_container = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_container.pack(fill="both", expand=True, pady=(20, 0))
        self.bottom_container.grid_columnconfigure(0, weight=3)
        self.bottom_container.grid_columnconfigure(1, weight=2)
        self.bottom_container.grid_rowconfigure(0, weight=1)
        
        # Left Panel - Top Attractions
        self.left_panel = ctk.CTkFrame(self.bottom_container, corner_radius=10)
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        self.left_title = ctk.CTkLabel(
            self.left_panel, text="🔥 Top Tourist Attractions", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.left_title.pack(anchor="w", padx=15, pady=15)
        
        self.places_scroll = ctk.CTkScrollableFrame(self.left_panel, fg_color="transparent")
        self.places_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Right Panel - System & DB Info
        self.right_panel = ctk.CTkFrame(self.bottom_container, corner_radius=10)
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        self.right_title = ctk.CTkLabel(
            self.right_panel, text="📌 System & Database Info", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.right_title.pack(anchor="w", padx=15, pady=15)
        
        self.info_text = ctk.CTkLabel(
            self.right_panel, text="Checking database...", justify="left", anchor="w",
            font=ctk.CTkFont(size=13), wraplength=300
        )
        self.info_text.pack(anchor="nw", padx=15, pady=5)

    def create_kpi_card(self, parent, title, value, color, column):
        card = ctk.CTkFrame(parent, height=100, corner_radius=8)
        card.grid(row=0, column=column, padx=5, sticky="ew")
        card.grid_propagate(False)
        
        canvas = tk.Canvas(card, width=5, bg=color, highlightthickness=0)
        canvas.pack(side="left", fill="y")
        
        text_frame = ctk.CTkFrame(card, fg_color="transparent")
        text_frame.pack(side="left", fill="both", expand=True, padx=15, pady=12)
        
        title_lbl = ctk.CTkLabel(text_frame, text=title, font=ctk.CTkFont(size=11), text_color="gray60")
        title_lbl.pack(anchor="w")
        
        val_lbl = ctk.CTkLabel(text_frame, text=value, font=ctk.CTkFont(size=20, weight="bold"))
        val_lbl.pack(anchor="w", pady=(2, 0))
        return val_lbl

    def refresh(self):
        try:
            kpis = get_kpi_metrics()
            self.card_rev.configure(text=f"${kpis['total_revenue']:,}")
            self.card_book.configure(text=f"{kpis['total_bookings']}")
            self.card_rating.configure(text=f"{kpis['avg_rating']} ★")
            self.card_cities.configure(text=f"{kpis['total_cities']}")
            
            db_size = os.path.getsize(DB_PATH) / 1024 if os.path.exists(DB_PATH) else 0
            self.info_text.configure(text=f"📂 Database Path:\n{DB_PATH}\n\n"
                                           f"💾 File Size: {db_size:.2f} KB\n\n"
                                           f"👥 Registered Tourists: {kpis['total_tourists']}\n\n"
                                           f"🏛️ Seeded Cities: {kpis['total_cities']}\n\n"
                                           f"⚡ System Status: Connected")
            
            for widget in self.places_scroll.winfo_children():
                widget.destroy()
                
            popular = get_popular_places(limit=5)
            for idx, p in enumerate(popular, 1):
                place_frame = ctk.CTkFrame(self.places_scroll, fg_color=("gray90", "gray25"), height=50, corner_radius=6)
                place_frame.pack(fill="x", pady=4, padx=2)
                place_frame.pack_propagate(False)
                
                rank_lbl = ctk.CTkLabel(
                    place_frame, text=f"#{idx}", width=35,
                    font=ctk.CTkFont(size=13, weight="bold"), text_color="#3B82F6"
                )
                rank_lbl.pack(side="left", padx=10)
                
                details_frame = ctk.CTkFrame(place_frame, fg_color="transparent")
                details_frame.pack(side="left", fill="both", expand=True, pady=6)
                
                name_lbl = ctk.CTkLabel(
                    details_frame, text=f"{p['place']} ({p['city']})",
                    font=ctk.CTkFont(size=13, weight="bold"), anchor="w"
                )
                name_lbl.pack(anchor="w")
                
                meta_lbl = ctk.CTkLabel(
                    details_frame, text=f"{p['category']} | {p['rating']} ★",
                    font=ctk.CTkFont(size=11), text_color="gray50", anchor="w"
                )
                meta_lbl.pack(anchor="w")
                
                stats_lbl = ctk.CTkLabel(
                    place_frame, text=f"{p['bookings']} bookings\n${p['revenue']:,}",
                    font=ctk.CTkFont(size=11), justify="right", padx=15
                )
                stats_lbl.pack(side="right")
        except Exception as e:
            self.info_text.configure(text=f"Failed to load dashboard data:\n{e}")


# ==========================================
# 2. SEARCH & EXPLORE FRAME (with Live Weather)
# ==========================================
class SearchFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Header
        self.title_label = ctk.CTkLabel(
            self, text="Search & Explore Destinations", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(anchor="w", pady=(0, 15))
        
        # Search Entry
        self.search_container = ctk.CTkFrame(self, fg_color="transparent")
        self.search_container.pack(fill="x", pady=5)
        
        self.search_entry = ctk.CTkEntry(
            self.search_container, placeholder_text="Type city or attraction name...", height=35
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<Return>", lambda event: self.perform_search())
        
        self.search_btn = ctk.CTkButton(
            self.search_container, text="Search", width=100, height=35, command=self.perform_search
        )
        self.search_btn.pack(side="left")
        
        # Main Split Content
        self.content_container = ctk.CTkFrame(self, fg_color="transparent")
        self.content_container.pack(fill="both", expand=True, pady=15)
        self.content_container.grid_columnconfigure(0, weight=2)
        self.content_container.grid_columnconfigure(1, weight=3)
        self.content_container.grid_rowconfigure(0, weight=1)
        
        # Left Panel - Results List
        self.results_panel = ctk.CTkFrame(self.content_container, corner_radius=10)
        self.results_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        self.results_title = ctk.CTkLabel(
            self.results_panel, text="Search Results", font=ctk.CTkFont(size=14, weight="bold")
        )
        self.results_title.pack(anchor="w", padx=15, pady=10)
        
        self.results_scroll = ctk.CTkScrollableFrame(self.results_panel, fg_color="transparent")
        self.results_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Right Panel - Details & Weather Scroll
        self.detail_panel = ctk.CTkFrame(self.content_container, corner_radius=10)
        self.detail_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        self.detail_title = ctk.CTkLabel(
            self.detail_panel, text="Destination Insights", font=ctk.CTkFont(size=16, weight="bold")
        )
        self.detail_title.pack(anchor="w", padx=15, pady=12)
        
        self.details_scroll = ctk.CTkScrollableFrame(self.detail_panel, fg_color="transparent")
        self.details_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        
        self.meta_label = ctk.CTkLabel(
            self.details_scroll, text="Select an attraction or city from results to view details.",
            justify="left", anchor="w", wraplength=450, font=ctk.CTkFont(size=13)
        )
        self.meta_label.pack(anchor="w", pady=5)
        
        # Live Weather Card
        self.weather_card = ctk.CTkFrame(self.details_scroll, corner_radius=8, fg_color=("gray95", "gray20"))
        self.weather_card.pack(fill="x", pady=(15, 5))
        self.weather_card.pack_forget()
        
        self.weather_title = ctk.CTkLabel(
            self.weather_card, text="🌦️ Current Local Weather", font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#10B981"
        )
        self.weather_title.pack(anchor="w", padx=15, pady=(10, 5))
        
        self.weather_lbl = ctk.CTkLabel(
            self.weather_card, text="Fetching forecast...", justify="left", anchor="w", font=ctk.CTkFont(size=12)
        )
        self.weather_lbl.pack(anchor="w", padx=15, pady=(0, 10))
        
        # Wikipedia summary
        self.wiki_section_lbl = ctk.CTkLabel(
            self.details_scroll, text="Wikipedia Overview:", font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#3B82F6"
        )
        self.wiki_section_lbl.pack(anchor="w", pady=(15, 5))
        self.wiki_section_lbl.pack_forget()
        
        self.wiki_box = ctk.CTkTextbox(
            self.details_scroll, height=180, wrap="word", fg_color=("gray95", "gray20"), state="disabled"
        )
        self.wiki_box.pack(fill="x", pady=5)
        self.wiki_box.pack_forget()

    def refresh(self):
        self.perform_search()

    def perform_search(self):
        query = self.search_entry.get().strip()
        for widget in self.results_scroll.winfo_children():
            widget.destroy()
            
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if not query:
            cursor.execute("SELECT id, name, country, description, population, climate, 'city' as type FROM cities LIMIT 12;")
            city_matches = cursor.fetchall()
            cursor.execute("SELECT id, name, category, rating, entry_fee, 'place' as type FROM places LIMIT 25;")
            place_matches = cursor.fetchall()
        else:
            q = f"%{query}%"
            cursor.execute("SELECT id, name, country, description, population, climate, 'city' as type FROM cities WHERE name LIKE ? OR country LIKE ?;", (q, q))
            city_matches = cursor.fetchall()
            cursor.execute("SELECT id, name, category, rating, entry_fee, 'place' as type FROM places WHERE name LIKE ? OR category LIKE ?;", (q, q))
            place_matches = cursor.fetchall()
            
        conn.close()
        
        items = list(city_matches) + list(place_matches)
        
        if not items:
            no_lbl = ctk.CTkLabel(self.results_scroll, text="No matches found.", text_color="gray50")
            no_lbl.pack(pady=20)
            return
            
        for item in items:
            item_type = item["type"]
            item_name = item["name"]
            
            btn_text = f"🏙️ {item_name} (City)" if item_type == "city" else f"📍 {item_name} ({item['category']})"
            
            row_btn = ctk.CTkButton(
                self.results_scroll, text=btn_text, anchor="w",
                fg_color="transparent", text_color=("gray10", "gray90"),
                hover_color=("gray80", "gray30"),
                command=lambda name=item_name, t=item_type, details=dict(item): self.show_details(name, t, details)
            )
            row_btn.pack(fill="x", pady=2, padx=2)

    def show_details(self, name, item_type, details):
        # Clean / Loading State
        self.wiki_box.configure(state="normal")
        self.wiki_box.delete("1.0", tk.END)
        self.wiki_box.insert("1.0", "Loading Wikipedia summary... ⏳")
        self.wiki_box.configure(state="disabled")
        
        self.weather_lbl.configure(text="Fetching forecast... ⏳")
        
        self.wiki_section_lbl.pack(anchor="w", pady=(15, 5))
        self.wiki_box.pack(fill="x", pady=5)
        self.weather_card.pack(fill="x", pady=(15, 5))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        city_for_weather = name
        
        if item_type == "city":
            cursor.execute("""
                SELECT COUNT(b.id) as bookings, SUM(b.cost) as revenue
                FROM bookings b
                JOIN places p ON b.place_id = p.id
                WHERE p.city_id = ? AND b.status != 'Cancelled';
            """, (details["id"],))
            stats = cursor.fetchone()
            
            self.detail_title.configure(text=f"🏙️ {name} (City)")
            self.meta_label.configure(
                text=f"🌍 Country: {details['country']}\n\n"
                     f"👥 Estimated Population: {details['population']:,}\n\n"
                     f"🌤️ Climate: {details['climate']}\n\n"
                     f"🎫 Completed Bookings: {stats['bookings'] or 0}\n\n"
                     f"💰 Total Generated Revenue: ${stats['revenue'] or 0.00:,.2f}"
            )
        else:
            cursor.execute("""
                SELECT c.name as city_name, COUNT(b.id) as bookings, SUM(b.cost) as revenue
                FROM places p
                JOIN cities c ON p.city_id = c.id
                LEFT JOIN bookings b ON b.place_id = p.id AND b.status != 'Cancelled'
                WHERE p.id = ?;
            """, (details["id"],))
            stats = cursor.fetchone()
            city_for_weather = stats["city_name"]
            
            self.detail_title.configure(text=f"📍 {name} (Attraction)")
            self.meta_label.configure(
                text=f"🏙️ Located In: {stats['city_name']}\n\n"
                     f"🏷️ Category: {details['category']}\n\n"
                     f"💵 Typical Ticket Cost: ${details['entry_fee']:.2f}\n\n"
                     f"★ Visitor Rating: {details['rating']} / 5.0\n\n"
                     f"🎫 Total Visitor Volume: {stats['bookings'] or 0} bookings\n\n"
                     f"💰 Generated Revenue: ${stats['revenue'] or 0.00:,.2f}"
            )
            
        conn.close()
        
        # Asynchronously fetch wiki summary and weather forecast in background thread
        threading.Thread(target=self.fetch_wiki_and_weather, args=(name, city_for_weather), daemon=True).start()

    def fetch_wiki_and_weather(self, wiki_title, weather_city):
        wiki_res = get_wikipedia_summary(wiki_title)
        weather_res = get_live_weather(weather_city)
        self.after(0, lambda: self.update_details_ui(wiki_res, weather_res))

    def update_details_ui(self, wiki_res, weather_res):
        # Update Wikipedia Box (Safe context)
        self.wiki_box.configure(state="normal")
        self.wiki_box.delete("1.0", tk.END)
        if wiki_res:
            self.wiki_box.insert("1.0", f"{wiki_res['summary']}\n\nRead more at:\n{wiki_res['url']}")
        else:
            self.wiki_box.insert("1.0", "Could not retrieve Wikipedia details for this location.")
        self.wiki_box.configure(state="disabled")
        
        # Update Weather Label
        if weather_res:
            self.weather_lbl.configure(
                text=f"🌡️ Temperature: {weather_res['temp']}°C\n\n"
                     f"🌬️ Wind Speed: {weather_res['wind']} km/h\n\n"
                     f"{weather_res['emoji']} Sky Condition: {weather_res['desc']} ({weather_res['status']})"
            )
        else:
            self.weather_lbl.configure(text="Weather forecast temporarily unavailable.")


# ==========================================
# 3. CHARTS & METRICS FRAME (with Filters, Forecast, Accommodation/Transport)
# ==========================================
class ChartsFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Header Layout
        self.title_label = ctk.CTkLabel(
            self, text="Analytical Reports & Visualizations", font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(anchor="w", pady=(0, 10))
        
        # Interactive Query Filter Bar
        self.filter_frame = ctk.CTkFrame(self, corner_radius=8)
        self.filter_frame.pack(fill="x", pady=(0, 15), padx=2)
        
        self.cat_lbl = ctk.CTkLabel(self.filter_frame, text="Category Filter:", font=ctk.CTkFont(size=11))
        self.cat_lbl.pack(side="left", padx=(15, 5), pady=10)
        
        self.cat_dropdown = ctk.CTkOptionMenu(
            self.filter_frame, width=120,
            values=["All", "Historical", "Nature", "Adventure", "Shopping", "Food", "Entertainment"],
            command=self.apply_filters
        )
        self.cat_dropdown.pack(side="left", padx=5)
        
        self.country_lbl = ctk.CTkLabel(self.filter_frame, text="Tourist Country:", font=ctk.CTkFont(size=11))
        self.country_lbl.pack(side="left", padx=(15, 5), pady=10)
        
        self.country_dropdown = ctk.CTkOptionMenu(
            self.filter_frame, width=130,
            values=["All", "USA", "Germany", "UK", "Canada", "Australia", "India", "Japan", "Brazil", "France", "China", "South Africa", "Mexico", "Spain", "Italy", "UAE"],
            command=self.apply_filters
        )
        self.country_dropdown.pack(side="left", padx=5)
        
        self.forecast_var = ctk.BooleanVar(value=False)
        self.forecast_chk = ctk.CTkCheckBox(
            self.filter_frame, text="Show 3-Month Forecast", variable=self.forecast_var,
            command=self.apply_filters, font=ctk.CTkFont(size=12)
        )
        self.forecast_chk.pack(side="left", padx=(25, 5))
        
        # Chart Navigation Selector
        self.selector = ctk.CTkSegmentedButton(
            self, 
            values=["Monthly Trends", "Popular Cities", "Revenue Category", "Demographics", "Travel Services", "Reviews & Sentiment"],
            command=self.load_chart
        )
        self.selector.pack(fill="x", pady=(0, 15))
        self.selector.set("Monthly Trends")
        
        # Canvas Container Frame
        self.chart_container = ctk.CTkFrame(self, fg_color="transparent")
        self.chart_container.pack(fill="both", expand=True)
        
        self.canvas_widget = None

    def refresh(self):
        self.load_chart(self.selector.get())

    def apply_filters(self, *args):
        self.load_chart(self.selector.get())

    def load_chart(self, chart_type):
        """Embeds Matplotlib charts dynamically into layout, applying query filters."""
        if self.canvas_widget:
            self.canvas_widget.destroy()
            
        cat_filter = self.cat_dropdown.get()
        country_filter = self.country_dropdown.get()
        show_forecast = self.forecast_var.get()
        
        plt.style.use("dark_background")
        fig, ax = plt.subplots(figsize=(7, 3.8), dpi=100)
        fig.patch.set_facecolor("#2b2b2b")
        ax.set_facecolor("#1f1f1f")
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#444444')
        ax.spines['bottom'].set_color('#444444')
        ax.tick_params(colors='#888888', labelsize=9)
        
        try:
            if chart_type == "Monthly Trends":
                trends = get_monthly_booking_trends(cat_filter, country_filter)
                if trends:
                    months = [t["month"] for t in trends]
                    rev = [t["revenue"] for t in trends]
                    books = [t["bookings"] for t in trends]
                    
                    # If forecasting selected
                    if show_forecast:
                        predictions = get_predictions(trends, months_ahead=3)
                        forecast_months = [p["month"] for p in predictions]
                        forecast_rev = [p["revenue"] for p in predictions]
                        forecast_books = [p["bookings"] for p in predictions]
                        
                        # Plot historical + predictions
                        ax.bar(months, books, color="#3B82F6", alpha=0.5, label="Historical Bookings")
                        ax.bar(forecast_months, forecast_books, color="#EF4444", alpha=0.4, hatch="//", label="Forecast Bookings")
                        
                        ax2 = ax.twinx()
                        ax2.plot(months, rev, color="#10B981", linewidth=2.5, marker="o", label="Historical Revenue ($)")
                        ax2.plot(forecast_months, forecast_rev, color="#F59E0B", linewidth=2.5, linestyle="--", marker="x", label="Forecast Revenue ($)")
                    else:
                        ax.bar(months, books, color="#3B82F6", alpha=0.6, label="Bookings Volume")
                        ax2 = ax.twinx()
                        ax2.plot(months, rev, color="#10B981", linewidth=2.5, marker="o", label="Revenue ($)")
                        
                    ax2.set_facecolor("none")
                    ax2.tick_params(colors="#10B981", labelsize=9)
                    ax2.spines['top'].set_visible(False)
                    ax2.spines['left'].set_visible(False)
                    ax2.spines['right'].set_color('#444444')
                    
                    ax.set_title("Monthly Booking & Revenue Trends (Filtered)", color="white", fontsize=11, pad=10)
                    ax.set_ylabel("Bookings Count", color="#3B82F6")
                    ax2.set_ylabel("Total Revenue ($)", color="#10B981")
                    fig.legend(loc="upper left", bbox_to_anchor=(0.12, 0.95), prop={'size': 7})
                else:
                    ax.text(0.5, 0.5, "No trends data matched filters.", ha="center")
                    
            elif chart_type == "Popular Cities":
                cities = get_revenue_by_city(cat_filter, country_filter)
                if cities:
                    names = [c["city"] for c in cities[:6]]
                    revenues = [c["revenue"] for c in cities[:6]]
                    
                    bars = ax.barh(names[::-1], revenues[::-1], color="#8B5CF6")
                    ax.set_title("Revenue Contribution by Top Cities (Filtered)", color="white", fontsize=11, pad=10)
                    ax.set_xlabel("Revenues generated ($)")
                    for bar in bars:
                        width = bar.get_width()
                        ax.text(width - (width*0.1), bar.get_y() + bar.get_height()/2, f"${width:,.0f}", 
                                va='center', ha='right', color='white', fontweight='bold', fontsize=8)
                else:
                    ax.text(0.5, 0.5, "No city statistics matched filters.", ha="center")
                    
            elif chart_type == "Revenue Category":
                categories = get_revenue_by_category(cat_filter, country_filter)
                if categories:
                    names = [c["category"] for c in categories]
                    revenues = [c["revenue"] for c in categories]
                    colors = ["#2B6CB0", "#319795", "#B83280", "#DD6B20", "#D69E2E", "#4A5568"]
                    ax.pie(revenues, labels=names, autopct='%1.1f%%', colors=colors[:len(names)],
                           textprops={'color': 'white', 'fontsize': 8}, startangle=90,
                           wedgeprops={'edgecolor': '#2b2b2b', 'linewidth': 1})
                    ax.set_title("Revenue Share by Attraction Category (Filtered)", color="white", fontsize=11, pad=10)
                else:
                    ax.text(0.5, 0.5, "No category statistics matched filters.", ha="center")
                    
            elif chart_type == "Demographics":
                demographics = get_tourist_demographics(cat_filter, country_filter)
                age_dist = demographics["age_distribution"]
                gender_ratio = demographics["gender_ratio"]
                
                fig.clf()
                fig.patch.set_facecolor("#2b2b2b")
                
                ax1 = fig.add_subplot(1, 2, 1)
                ax1.set_facecolor("#1f1f1f")
                ages = list(age_dist.keys())
                counts = list(age_dist.values())
                ax1.bar(ages, counts, color="#F59E0B", width=0.6)
                ax1.set_title("Age Distribution (Filtered)", color="white", fontsize=10, pad=10)
                ax1.set_ylabel("Tourists Count")
                ax1.tick_params(colors='#888888', labelsize=8)
                ax1.spines['top'].set_visible(False)
                ax1.spines['right'].set_visible(False)
                
                ax2 = fig.add_subplot(1, 2, 2)
                ax2.set_facecolor("#1f1f1f")
                genders = list(gender_ratio.keys())
                g_counts = list(gender_ratio.values())
                ax2.pie(g_counts, labels=genders, autopct='%1.1f%%', colors=["#3B82F6", "#EC4899", "#8B5CF6"],
                        textprops={'color': 'white', 'fontsize': 8}, startangle=90,
                        wedgeprops={'edgecolor': '#2b2b2b', 'linewidth': 1})
                ax2.set_title("Gender Breakdown", color="white", fontsize=10, pad=10)
                
            elif chart_type == "Travel Services":
                # Render side-by-side Accommodation and Transport choices
                accoms = get_accommodation_stats(cat_filter, country_filter)
                transports = get_transport_stats(cat_filter, country_filter)
                
                fig.clf()
                fig.patch.set_facecolor("#2b2b2b")
                
                # Subplot 1: Accommodations
                ax1 = fig.add_subplot(1, 2, 1)
                ax1.set_facecolor("#1f1f1f")
                if accoms:
                    names = [a["type"] for a in accoms]
                    counts = [a["count"] for a in accoms]
                    ax1.pie(counts, labels=names, autopct='%1.1f%%', colors=["#10B981", "#3B82F6", "#8B5CF6", "#6B7280"],
                            textprops={'color': 'white', 'fontsize': 8}, startangle=90,
                            wedgeprops={'edgecolor': '#2b2b2b', 'linewidth': 1})
                    ax1.set_title("Accommodation Type", color="white", fontsize=10, pad=10)
                else:
                    ax1.text(0.5, 0.5, "No data matching filters.", ha="center")
                    
                # Subplot 2: Transports
                ax2 = fig.add_subplot(1, 2, 2)
                ax2.set_facecolor("#1f1f1f")
                if transports:
                    names = [t["type"] for t in transports]
                    counts = [t["count"] for t in transports]
                    ax2.pie(counts, labels=names, autopct='%1.1f%%', colors=["#EC4899", "#F59E0B", "#2B6CB0", "#4A5568"],
                            textprops={'color': 'white', 'fontsize': 8}, startangle=90,
                            wedgeprops={'edgecolor': '#2b2b2b', 'linewidth': 1})
                    ax2.set_title("Transport Selection", color="white", fontsize=10, pad=10)
                else:
                    ax2.text(0.5, 0.5, "No data matching filters.", ha="center")
                
            elif chart_type == "Reviews & Sentiment":
                from src.analyzer import get_sentiment_stats
                stats = get_sentiment_stats(cat_filter, country_filter)
                
                fig.clf()
                fig.patch.set_facecolor("#2b2b2b")
                
                # Subplot 1: Sentiment Pie Chart
                ax1 = fig.add_subplot(1, 2, 1)
                ax1.set_facecolor("#1f1f1f")
                
                labels = list(stats.keys())
                sizes = list(stats.values())
                
                if sum(sizes) > 0:
                    colors = ["#10B981", "#F59E0B", "#EF4444"] # Positive, Neutral, Negative
                    ax1.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors,
                            textprops={'color': 'white', 'fontsize': 8}, startangle=90,
                            wedgeprops={'edgecolor': '#2b2b2b', 'linewidth': 1})
                    ax1.set_title("Feedback Sentiment Breakdown", color="white", fontsize=10, pad=10)
                else:
                    ax1.text(0.5, 0.5, "No sentiment data matching filters.", ha="center")
                    
                # Subplot 2: Average Rating by Category
                ax2 = fig.add_subplot(1, 2, 2)
                ax2.set_facecolor("#1f1f1f")
                
                # Fetch categories average rating
                conn = get_db_connection()
                cursor = conn.cursor()
                filter_clause, params = build_filter_clause(cat_filter, country_filter)
                query = f"""
                    SELECT p.category, AVG(r.rating) as avg_rating
                    FROM reviews r
                    JOIN places p ON r.place_id = p.id
                    JOIN tourists t ON r.tourist_id = t.id
                    WHERE 1=1 {filter_clause}
                    GROUP BY p.category
                    ORDER BY avg_rating DESC;
                """
                cursor.execute(query, params)
                cat_rows = cursor.fetchall()
                conn.close()
                
                if cat_rows:
                    cat_names = [c["category"] for c in cat_rows]
                    cat_avgs = [c["avg_rating"] for c in cat_rows]
                    ax2.bar(cat_names, cat_avgs, color="#F59E0B", width=0.5)
                    ax2.set_ylim(0, 5.2)
                    ax2.set_ylabel("Average Rating")
                    ax2.set_title("Avg Rating by Category", color="white", fontsize=10, pad=10)
                    ax2.tick_params(colors='#888888', labelsize=8)
                    for tick in ax2.get_xticklabels():
                        tick.set_rotation(15)
                else:
                    ax2.text(0.5, 0.5, "No rating data matching filters.", ha="center")
                
        except Exception as e:
            ax.text(0.5, 0.5, f"Failed to plot: {e}", ha="center", color="red")
            
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        self.canvas_widget = canvas.get_tk_widget()
        self.canvas_widget.pack(fill="both", expand=True)
        canvas.draw()
        plt.close(fig)


# ==========================================
# 4. AI INSIGHTS & REPORTS FRAME
# ==========================================
class AIFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Header layout
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(0, 15))
        
        self.title_label = ctk.CTkLabel(
            self.header_frame, text="Smart AI Insights & Corporate Reports", font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(side="left", anchor="w")
        
        # Download CTA button
        self.report_btn = ctk.CTkButton(
            self.header_frame, text="📥 Generate PDF Report", 
            fg_color="#10B981", hover_color="#059669",
            font=ctk.CTkFont(weight="bold"),
            command=self.build_report
        )
        self.report_btn.pack(side="right")
        
        # Status message
        self.status_lbl = ctk.CTkLabel(
            self, text="", text_color="gray50", font=ctk.CTkFont(size=12)
        )
        self.status_lbl.pack(anchor="e", pady=(0, 10))
        
        # Insight Scroll Area
        self.insights_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.insights_scroll.pack(fill="both", expand=True)

    def refresh(self):
        for widget in self.insights_scroll.winfo_children():
            widget.destroy()
            
        insights = generate_ai_insights()
        
        if not insights:
            no_lbl = ctk.CTkLabel(
                self.insights_scroll, text="No insights available. Ensure data is seeded in settings.", text_color="gray50"
            )
            no_lbl.pack(pady=40)
            return
            
        color_map = {
            "success": "#10B981",
            "warning": "#F59E0B",
            "danger": "#EF4444",
            "info": "#3B82F6"
        }
        
        for ins in insights:
            ins_type = ins.get("type", "info")
            border_color = color_map.get(ins_type, "#3B82F6")
            
            card = ctk.CTkFrame(self.insights_scroll, corner_radius=8)
            card.pack(fill="x", pady=8, padx=2)
            
            border = tk.Canvas(card, width=6, bg=border_color, highlightthickness=0)
            border.pack(side="left", fill="y")
            
            content_frame = ctk.CTkFrame(card, fg_color="transparent")
            content_frame.pack(side="left", fill="both", expand=True, padx=15, pady=15)
            
            title_lbl = ctk.CTkLabel(
                content_frame, text=ins["title"], font=ctk.CTkFont(size=15, weight="bold"), text_color=border_color
            )
            title_lbl.pack(anchor="w", pady=(0, 5))
            
            text_lbl = ctk.CTkLabel(
                content_frame, text=ins["text"], font=ctk.CTkFont(size=13),
                justify="left", anchor="w", wraplength=700
            )
            text_lbl.pack(anchor="w")

    def build_report(self):
        self.status_lbl.configure(text="Generating PDF report... Please wait.")
        self.update()
        try:
            filename = f"tourism_report_{int(os.path.getmtime(DB_PATH) if os.path.exists(DB_PATH) else 0)}.pdf"
            pdf_path = generate_pdf_report(filename)
            self.status_lbl.configure(text=f"Report successfully compiled! Saved to: {pdf_path}")
            
            if sys.platform == "win32":
                os.startfile(pdf_path)
            messagebox.showinfo("PDF Generated", f"Executive PDF report created successfully at:\n\n{pdf_path}")
        except Exception as e:
            self.status_lbl.configure(text="Report compile failed.")
            messagebox.showerror("Error", f"Failed to write PDF report:\n{e}")


# ==========================================
# 5. SETTINGS & RE-SEEDING FRAME (with CSV Exporter)
# ==========================================
class SettingsFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Header
        self.title_label = ctk.CTkLabel(
            self, text="Application Database Settings", font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(anchor="w", pady=(0, 20))
        
        # Seeding Settings Panel
        self.settings_card = ctk.CTkFrame(self, corner_radius=10)
        self.settings_card.pack(fill="x", pady=5, padx=2)
        
        self.settings_title = ctk.CTkLabel(
            self.settings_card, text="⚙️ Seed Mock Data Configurations", font=ctk.CTkFont(size=16, weight="bold")
        )
        self.settings_title.pack(anchor="w", padx=20, pady=(20, 15))
        
        # 1. Tourists quantity
        self.tourist_lbl = ctk.CTkLabel(
            self.settings_card, text="Tourists Database count (Faker generated): 150", font=ctk.CTkFont(size=13)
        )
        self.tourist_lbl.pack(anchor="w", padx=20)
        
        self.tourist_slider = ctk.CTkSlider(
            self.settings_card, from_=50, to=500, number_of_steps=9, command=self.update_tourist_lbl
        )
        self.tourist_slider.set(150)
        self.tourist_slider.pack(fill="x", padx=20, pady=(0, 15))
        
        # 2. Bookings quantity
        self.booking_lbl = ctk.CTkLabel(
            self.settings_card, text="Bookings Database count (Faker generated): 800", font=ctk.CTkFont(size=13)
        )
        self.booking_lbl.pack(anchor="w", padx=20)
        
        self.booking_slider = ctk.CTkSlider(
            self.settings_card, from_=100, to=1500, number_of_steps=28, command=self.update_booking_lbl
        )
        self.booking_slider.set(800)
        self.booking_slider.pack(fill="x", padx=20, pady=(0, 20))
        
        # Controls Frame
        self.controls = ctk.CTkFrame(self.settings_card, fg_color="transparent")
        self.controls.pack(fill="x", padx=20, pady=(0, 20))
        
        self.seed_btn = ctk.CTkButton(
            self.controls, text="🔄 Regenerate & Seed Database",
            fg_color="#3B82F6", hover_color="#2563EB",
            font=ctk.CTkFont(weight="bold"), command=self.seed_db
        )
        self.seed_btn.pack(side="left", padx=(0, 10))
        
        self.clear_btn = ctk.CTkButton(
            self.controls, text="🗑️ Purge Database Records",
            fg_color="#EF4444", hover_color="#DC2626",
            font=ctk.CTkFont(weight="bold"), command=self.purge_db
        )
        self.clear_btn.pack(side="left", padx=(0, 10))
        
        self.export_btn = ctk.CTkButton(
            self.controls, text="📤 Export Bookings CSV",
            fg_color="#F59E0B", hover_color="#D97706",
            font=ctk.CTkFont(weight="bold"), command=self.export_to_csv
        )
        self.export_btn.pack(side="left")
        
        # Status Label
        self.status_text = ctk.CTkLabel(
            self, text="", text_color="gray50", font=ctk.CTkFont(size=12)
        )
        self.status_text.pack(anchor="w", pady=10)

    def refresh(self):
        if os.path.exists(DB_PATH):
            size = os.path.getsize(DB_PATH) / 1024
            self.status_text.configure(text=f"Database active. Size: {size:.2f} KB | Path: {DB_PATH}")
        else:
            self.status_text.configure(text="Database file not found. Click seed to create.", text_color="#EF4444")

    def update_tourist_lbl(self, val):
        self.tourist_lbl.configure(text=f"Tourists count (Faker generated): {int(val)}")

    def update_booking_lbl(self, val):
        self.booking_lbl.configure(text=f"Bookings count (Faker generated): {int(val)}")

    def seed_db(self):
        num_tourists = int(self.tourist_slider.get())
        num_bookings = int(self.booking_slider.get())
        
        self.status_text.configure(text="Generating mock data... (this might take a few seconds) ⏳")
        self.seed_btn.configure(state="disabled")
        self.clear_btn.configure(state="disabled")
        self.update()
        
        def run_thread():
            try:
                generate_mock_data(num_tourists, num_bookings)
                self.after(0, lambda: self.seeding_complete(True))
            except Exception as e:
                self.after(0, lambda err=e: self.seeding_complete(False, str(err)))
                
        threading.Thread(target=run_thread, daemon=True).start()

    def seeding_complete(self, success, error_msg=""):
        self.seed_btn.configure(state="normal")
        self.clear_btn.configure(state="normal")
        if success:
            self.status_text.configure(text="Database successfully populated!", text_color="#10B981")
            messagebox.showinfo("Success", "Database re-seeded successfully!")
            self.refresh()
        else:
            self.status_text.configure(text=f"Error: {error_msg}", text_color="#EF4444")
            messagebox.showerror("Error", f"Failed to seed database:\n{error_msg}")

    def purge_db(self):
        confirm = messagebox.askyesno("Confirm Purge", "Are you sure you want to delete all database tables? This action is irreversible.")
        if confirm:
            from src.db_manager import clear_db
            try:
                clear_db()
                self.status_text.configure(text="Database tables deleted successfully.", text_color="#EF4444")
                messagebox.showinfo("Purged", "Database cleared successfully.")
            except Exception as e:
                messagebox.showerror("Error", f"Purge failed:\n{e}")

    def export_to_csv(self):
        """Fetch raw bookings data and write to CSV file."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT b.id, t.name as tourist, t.country as tourist_country, p.name as place, c.name as city, 
                       b.booking_date, b.visit_date, b.cost, b.status, b.accommodation, b.transport
                FROM bookings b
                JOIN tourists t ON b.tourist_id = t.id
                JOIN places p ON b.place_id = p.id
                JOIN cities c ON p.city_id = c.id
                ORDER BY b.booking_date DESC;
            """)
            rows = cursor.fetchall()
            import csv
            
            project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            exports_dir = os.path.join(project_dir, "exports")
            os.makedirs(exports_dir, exist_ok=True)
            csv_path = os.path.join(exports_dir, "bookings_export.csv")
            
            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Booking ID", "Tourist Name", "Tourist Country", "Attraction Name", "City", 
                                 "Booking Date", "Visit Date", "Total Cost ($)", "Status", "Accommodation", "Transport"])
                for r in rows:
                    writer.writerow(list(r))
            messagebox.showinfo("Export Successful", f"Bookings successfully exported to:\n\n{csv_path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export CSV:\n{e}")
        finally:
            conn.close()


# ==========================================
# 6. BOOKINGS & ITINERARY PLANNER FRAME
# ==========================================
class BookingsFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Header
        self.title_label = ctk.CTkLabel(
            self, text="Bookings & Itinerary Planner", font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(anchor="w", pady=(0, 10))
        
        # Segmented Button to switch between Manage and Planner
        self.mode_selector = ctk.CTkSegmentedButton(
            self, values=["Manage Bookings", "Budget Itinerary Planner"],
            command=self.toggle_mode
        )
        self.mode_selector.pack(fill="x", pady=(0, 15))
        self.mode_selector.set("Manage Bookings")
        
        # Main container frames
        self.manage_container = ctk.CTkFrame(self, fg_color="transparent")
        self.manage_container.pack(fill="both", expand=True)
        
        self.planner_container = ctk.CTkFrame(self, fg_color="transparent")
        
        # --- 1. MANAGE BOOKINGS SUB-INTERFACE ---
        self.manage_container.grid_columnconfigure(0, weight=3)
        self.manage_container.grid_columnconfigure(1, weight=2)
        self.manage_container.grid_rowconfigure(0, weight=1)
        
        # Left Panel - Bookings List
        self.list_panel = ctk.CTkFrame(self.manage_container, corner_radius=10)
        self.list_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        self.list_header = ctk.CTkFrame(self.list_panel, fg_color="transparent")
        self.list_header.pack(fill="x", padx=15, pady=10)
        
        self.list_title = ctk.CTkLabel(
            self.list_header, text="Active Bookings", font=ctk.CTkFont(size=16, weight="bold")
        )
        self.list_title.pack(side="left")
        
        # Search & Filter
        self.current_page = 1
        self.total_pages = 1

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.refresh_bookings_list(reset_page=True))
        self.search_entry = ctk.CTkEntry(
            self.list_header, placeholder_text="Search tourist...", width=140, height=25, textvariable=self.search_var
        )
        self.search_entry.pack(side="right", padx=(10, 0))
        
        self.status_filter = ctk.CTkOptionMenu(
            self.list_header, width=110, height=25, values=["All", "Confirmed", "Completed", "Cancelled"],
            command=lambda val: self.refresh_bookings_list(reset_page=True)
        )
        self.status_filter.pack(side="right")
        self.status_filter.set("All")
        
        self.bookings_scroll = ctk.CTkScrollableFrame(self.list_panel, fg_color="transparent")
        self.bookings_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 5))

        # Pagination Controls
        self.pagination_frame = ctk.CTkFrame(self.list_panel, fg_color="transparent")
        self.pagination_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        self.prev_btn = ctk.CTkButton(
            self.pagination_frame, text="◀ Prev", width=70, height=25,
            command=self.prev_page
        )
        self.prev_btn.pack(side="left")
        
        self.page_lbl = ctk.CTkLabel(
            self.pagination_frame, text="Page 1 of 1", font=ctk.CTkFont(size=12)
        )
        self.page_lbl.pack(side="left", fill="x", expand=True)
        
        self.next_btn = ctk.CTkButton(
            self.pagination_frame, text="Next ▶", width=70, height=25,
            command=self.next_page
        )
        self.next_btn.pack(side="right")
        
        # Right Panel - Quick Book Form
        self.form_panel = ctk.CTkFrame(self.manage_container, corner_radius=10)
        self.form_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        self.form_title = ctk.CTkLabel(
            self.form_panel, text="➕ Quick Book Trip", font=ctk.CTkFont(size=16, weight="bold")
        )
        self.form_title.pack(anchor="w", padx=20, pady=(15, 10))
        
        # Tourist Select
        self.tourist_lbl = ctk.CTkLabel(self.form_panel, text="Select Tourist:", font=ctk.CTkFont(size=12))
        self.tourist_lbl.pack(anchor="w", padx=20)
        self.tourist_dropdown = ctk.CTkOptionMenu(self.form_panel, values=[])
        self.tourist_dropdown.pack(fill="x", padx=20, pady=(0, 10))
        
        # City Select
        self.city_lbl = ctk.CTkLabel(self.form_panel, text="Select City:", font=ctk.CTkFont(size=12))
        self.city_lbl.pack(anchor="w", padx=20)
        self.city_dropdown = ctk.CTkOptionMenu(self.form_panel, values=[], command=self.update_attractions_dropdown)
        self.city_dropdown.pack(fill="x", padx=20, pady=(0, 10))
        
        # Attraction Select
        self.place_lbl = ctk.CTkLabel(self.form_panel, text="Select Attraction:", font=ctk.CTkFont(size=12))
        self.place_lbl.pack(anchor="w", padx=20)
        self.place_dropdown = ctk.CTkOptionMenu(self.form_panel, values=[], command=self.update_live_cost)
        self.place_dropdown.pack(fill="x", padx=20, pady=(0, 10))
        
        # Accommodation & Transport
        self.accom_lbl = ctk.CTkLabel(self.form_panel, text="Accommodation Choice:", font=ctk.CTkFont(size=12))
        self.accom_lbl.pack(anchor="w", padx=20)
        self.accom_dropdown = ctk.CTkOptionMenu(
            self.form_panel, values=list(ACCOMMODATION_RATES.keys()), command=self.update_live_cost
        )
        self.accom_dropdown.pack(fill="x", padx=20, pady=(0, 10))
        self.accom_dropdown.set("Hotel")
        
        self.trans_lbl = ctk.CTkLabel(self.form_panel, text="Transport Selection:", font=ctk.CTkFont(size=12))
        self.trans_lbl.pack(anchor="w", padx=20)
        self.trans_dropdown = ctk.CTkOptionMenu(
            self.form_panel, values=list(TRANSPORT_RATES.keys()), command=self.update_live_cost
        )
        self.trans_dropdown.pack(fill="x", padx=20, pady=(0, 10))
        self.trans_dropdown.set("Train")
        
        # Visit Date
        self.date_lbl = ctk.CTkLabel(self.form_panel, text="Visit Date (YYYY-MM-DD):", font=ctk.CTkFont(size=12))
        self.date_lbl.pack(anchor="w", padx=20)
        self.date_entry = ctk.CTkEntry(self.form_panel, placeholder_text="e.g. 2026-08-15")
        self.date_entry.pack(fill="x", padx=20, pady=(0, 10))
        # Set default date to 10 days from now
        self.date_entry.insert(0, (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d"))
        
        # Live Cost Calculation
        self.cost_lbl = ctk.CTkLabel(
            self.form_panel, text="Estimated Cost: $0.00", font=ctk.CTkFont(size=14, weight="bold"), text_color="#10B981"
        )
        self.cost_lbl.pack(anchor="w", padx=20, pady=5)
        
        # Book Button
        self.book_btn = ctk.CTkButton(
            self.form_panel, text="Book Trip", fg_color="#3B82F6", hover_color="#2563EB",
            font=ctk.CTkFont(weight="bold"), command=self.create_booking
        )
        self.book_btn.pack(fill="x", padx=20, pady=15)
        
        # --- 2. BUDGET ITINERARY PLANNER SUB-INTERFACE ---
        self.planner_container.grid_columnconfigure(0, weight=2)
        self.planner_container.grid_columnconfigure(1, weight=3)
        self.planner_container.grid_rowconfigure(0, weight=1)
        
        # Left Panel - Input Parameters
        self.planner_input_panel = ctk.CTkFrame(self.planner_container, corner_radius=10)
        self.planner_input_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        self.planner_title = ctk.CTkLabel(
            self.planner_input_panel, text="📅 Plan Within Budget", font=ctk.CTkFont(size=16, weight="bold")
        )
        self.planner_title.pack(anchor="w", padx=20, pady=(20, 15))
        
        self.p_tourist_lbl = ctk.CTkLabel(self.planner_input_panel, text="Select Tourist:", font=ctk.CTkFont(size=12))
        self.p_tourist_lbl.pack(anchor="w", padx=20)
        self.p_tourist_dropdown = ctk.CTkOptionMenu(self.planner_input_panel, values=[])
        self.p_tourist_dropdown.pack(fill="x", padx=20, pady=(0, 15))
        
        self.p_city_lbl = ctk.CTkLabel(self.planner_input_panel, text="Select Destination City:", font=ctk.CTkFont(size=12))
        self.p_city_lbl.pack(anchor="w", padx=20)
        self.p_city_dropdown = ctk.CTkOptionMenu(self.planner_input_panel, values=[])
        self.p_city_dropdown.pack(fill="x", padx=20, pady=(0, 15))
        
        self.p_budget_lbl = ctk.CTkLabel(self.planner_input_panel, text="Maximum Budget ($):", font=ctk.CTkFont(size=12))
        self.p_budget_lbl.pack(anchor="w", padx=20)
        self.p_budget_entry = ctk.CTkEntry(self.planner_input_panel, placeholder_text="e.g. 500")
        self.p_budget_entry.pack(fill="x", padx=20, pady=(0, 20))
        self.p_budget_entry.insert(0, "400")
        
        self.plan_btn = ctk.CTkButton(
            self.planner_input_panel, text="🔍 Search Packages", fg_color="#8B5CF6", hover_color="#7C3AED",
            font=ctk.CTkFont(weight="bold"), command=self.generate_itineraries
        )
        self.plan_btn.pack(fill="x", padx=20, pady=10)
        
        # Right Panel - Recommendations & Chart
        self.planner_res_panel = ctk.CTkFrame(self.planner_container, corner_radius=10)
        self.planner_res_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        self.res_title = ctk.CTkLabel(
            self.planner_res_panel, text="Recommended Packages", font=ctk.CTkFont(size=16, weight="bold")
        )
        self.res_title.pack(anchor="w", padx=20, pady=(15, 10))
        
        # Visual Cost Breakdown Canvas Container
        self.visual_frame = ctk.CTkFrame(self.planner_res_panel, height=160, fg_color="transparent")
        self.visual_frame.pack(fill="x", padx=15, pady=5)
        self.visual_canvas = None
        
        self.res_scroll = ctk.CTkScrollableFrame(self.planner_res_panel, fg_color="transparent")
        self.res_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # State variables
        self.tourists_data = []
        self.cities_data = []
        self.places_data = []
        
    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.refresh_bookings_list(reset_page=False)

    def next_page(self):
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.refresh_bookings_list(reset_page=False)

    def refresh(self):
        self.load_dropdown_data()
        self.toggle_mode(self.mode_selector.get())
        
    def toggle_mode(self, mode):
        if mode == "Manage Bookings":
            self.planner_container.pack_forget()
            self.manage_container.pack(fill="both", expand=True)
            self.refresh_bookings_list(reset_page=True)
        else:
            self.manage_container.pack_forget()
            self.planner_container.pack(fill="both", expand=True)
            self.generate_itineraries()
            
    def load_dropdown_data(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Load tourists
        cursor.execute("SELECT id, name, country FROM tourists ORDER BY name ASC;")
        self.tourists_data = cursor.fetchall()
        t_names = [f"{t['name']} ({t['country']})" for t in self.tourists_data]
        self.tourist_dropdown.configure(values=t_names)
        self.p_tourist_dropdown.configure(values=t_names)
        if t_names:
            self.tourist_dropdown.set(t_names[0])
            self.p_tourist_dropdown.set(t_names[0])
            
        # Load cities
        cursor.execute("SELECT id, name, country FROM cities ORDER BY name ASC;")
        self.cities_data = cursor.fetchall()
        c_names = [f"{c['name']} ({c['country']})" for c in self.cities_data]
        self.city_dropdown.configure(values=c_names)
        self.p_city_dropdown.configure(values=c_names)
        if c_names:
            self.city_dropdown.set(c_names[0])
            self.p_city_dropdown.set(c_names[0])
            
        conn.close()
        self.update_attractions_dropdown()
        
    def update_attractions_dropdown(self, *args):
        selected_city_str = self.city_dropdown.get()
        if not selected_city_str or not self.cities_data:
            return
            
        # Find matching city ID
        city_id = None
        for c in self.cities_data:
            if f"{c['name']} ({c['country']})" == selected_city_str:
                city_id = c["id"]
                break
                
        if city_id is not None:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, entry_fee FROM places WHERE city_id = ? ORDER BY name ASC;", (city_id,))
            self.places_data = cursor.fetchall()
            conn.close()
            
            p_names = [f"{p['name']} (${p['entry_fee']:.2f})" for p in self.places_data]
            self.place_dropdown.configure(values=p_names)
            if p_names:
                self.place_dropdown.set(p_names[0])
            else:
                self.place_dropdown.set("No Attractions")
        self.update_live_cost()
        
    def update_live_cost(self, *args):
        selected_place_str = self.place_dropdown.get()
        if not selected_place_str or selected_place_str == "No Attractions":
            self.cost_lbl.configure(text="Estimated Cost: $0.00")
            return
            
        # Get entry fee
        entry_fee = 0.0
        for p in self.places_data:
            if f"{p['name']} (${p['entry_fee']:.2f})" == selected_place_str:
                entry_fee = p["entry_fee"]
                break
                
        accom_choice = self.accom_dropdown.get()
        trans_choice = self.trans_dropdown.get()
        
        accom_cost = ACCOMMODATION_RATES.get(accom_choice, 0.0)
        trans_cost = TRANSPORT_RATES.get(trans_choice, 0.0)
        
        total_cost = entry_fee + accom_cost + trans_cost
        self.cost_lbl.configure(text=f"Estimated Cost: ${total_cost:.2f}")
        
    def create_booking(self):
        # Retrieve form data
        selected_tourist_str = self.tourist_dropdown.get()
        selected_place_str = self.place_dropdown.get()
        
        if not selected_tourist_str or not selected_place_str or selected_place_str == "No Attractions":
            messagebox.showerror("Error", "Please fill in all details.")
            return
            
        tourist_id = None
        for t in self.tourists_data:
            if f"{t['name']} ({t['country']})" == selected_tourist_str:
                tourist_id = t["id"]
                break
                
        place_id = None
        entry_fee = 0.0
        for p in self.places_data:
            if f"{p['name']} (${p['entry_fee']:.2f})" == selected_place_str:
                place_id = p["id"]
                entry_fee = p["entry_fee"]
                break
                
        visit_date = self.date_entry.get().strip()
        # Verify date format using simple regex
        import re
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", visit_date):
            messagebox.showerror("Error", "Visit date must be in YYYY-MM-DD format.")
            return
            
        accom = self.accom_dropdown.get()
        trans = self.trans_dropdown.get()
        
        cost = entry_fee + ACCOMMODATION_RATES.get(accom, 0.0) + TRANSPORT_RATES.get(trans, 0.0)
        booking_date = datetime.now().strftime("%Y-%m-%d")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO bookings (tourist_id, place_id, booking_date, visit_date, cost, status, accommodation, transport)
                VALUES (?, ?, ?, ?, ?, 'Confirmed', ?, ?);
            """, (tourist_id, place_id, booking_date, visit_date, cost, accom, trans))
            conn.commit()
            messagebox.showinfo("Success", "Booking created successfully!")
            self.refresh_bookings_list()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to book trip: {e}")
        finally:
            conn.close()
            
    def refresh_bookings_list(self, reset_page=True):
        if reset_page:
            self.current_page = 1

        # Clear scroll frame
        for w in self.bookings_scroll.winfo_children():
            w.destroy()
            
        search_q = self.search_var.get().strip().lower()
        status_f = self.status_filter.get()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Build query
        clauses = []
        params = []
        if status_f != "All":
            clauses.append("b.status = ?")
            params.append(status_f)
            
        clause_str = " AND ".join(clauses)
        if clause_str:
            clause_str = f"AND {clause_str}"
            
        query = f"""
            SELECT b.id, t.name as tourist_name, p.name as place_name, c.name as city_name, 
                   b.booking_date, b.visit_date, b.cost, b.status, b.accommodation, b.transport
            FROM bookings b
            JOIN tourists t ON b.tourist_id = t.id
            JOIN places p ON b.place_id = p.id
            JOIN cities c ON p.city_id = c.id
            WHERE 1=1 {clause_str}
            ORDER BY b.id DESC;
        """
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        filtered_rows = []
        for r in rows:
            if search_q and search_q not in r["tourist_name"].lower():
                continue
            filtered_rows.append(r)
            
        page_size = 50
        import math
        self.total_pages = max(1, math.ceil(len(filtered_rows) / page_size))
        
        # Keep current page in bounds
        if self.current_page > self.total_pages:
            self.current_page = self.total_pages
        if self.current_page < 1:
            self.current_page = 1
            
        # Update pagination controls
        self.page_lbl.configure(text=f"Page {self.current_page} of {self.total_pages}")
        
        # Enable/disable buttons based on page index
        if self.current_page == 1:
            self.prev_btn.configure(state="disabled")
        else:
            self.prev_btn.configure(state="normal")
            
        if self.current_page == self.total_pages:
            self.next_btn.configure(state="disabled")
        else:
            self.next_btn.configure(state="normal")
            
        if not filtered_rows:
            no_lbl = ctk.CTkLabel(self.bookings_scroll, text="No bookings match search filters.", text_color="gray50")
            no_lbl.pack(pady=20)
            return
            
        # Slice for the current page
        start_idx = (self.current_page - 1) * page_size
        end_idx = start_idx + page_size
        page_rows = filtered_rows[start_idx:end_idx]
            
        status_colors = {
            "Confirmed": "#3B82F6",
            "Completed": "#10B981",
            "Cancelled": "#EF4444"
        }
        
        for r in page_rows:
            bid = r["id"]
            bstatus = r["status"]
            border_color = status_colors.get(bstatus, "#3B82F6")
            
            card = ctk.CTkFrame(self.bookings_scroll, height=80, corner_radius=6)
            card.pack(fill="x", pady=4, padx=2)
            card.pack_propagate(False)
            
            # Left colored bar
            canvas = tk.Canvas(card, width=4, bg=border_color, highlightthickness=0)
            canvas.pack(side="left", fill="y")
            
            # Text info
            text_frame = ctk.CTkFrame(card, fg_color="transparent")
            text_frame.pack(side="left", fill="both", expand=True, padx=12, pady=8)
            
            title_lbl = ctk.CTkLabel(
                text_frame, text=f"{r['tourist_name']} ➔ {r['place_name']} ({r['city_name']})",
                font=ctk.CTkFont(size=12, weight="bold"), anchor="w"
            )
            title_lbl.pack(anchor="w")
            
            details_str = f"Date: {r['visit_date']} | Stay: {r['accommodation']} | Ride: {r['transport']}"
            details_lbl = ctk.CTkLabel(text_frame, text=details_str, font=ctk.CTkFont(size=10), text_color="gray50", anchor="w")
            details_lbl.pack(anchor="w")
            
            # Cost and status
            side_frame = ctk.CTkFrame(card, fg_color="transparent")
            side_frame.pack(side="right", fill="both", padx=10, pady=8)
            
            cost_lbl = ctk.CTkLabel(side_frame, text=f"${r['cost']:.2f}", font=ctk.CTkFont(size=12, weight="bold"), anchor="e")
            cost_lbl.pack(anchor="e")
            
            status_lbl = ctk.CTkLabel(side_frame, text=bstatus, font=ctk.CTkFont(size=9, weight="bold"), text_color=border_color, anchor="e")
            status_lbl.pack(anchor="e")
            
            # Action Buttons
            if bstatus == "Confirmed":
                btn_frame = ctk.CTkFrame(side_frame, fg_color="transparent")
                btn_frame.pack(anchor="e", pady=(2, 0))
                
                check_btn = ctk.CTkButton(
                    btn_frame, text="✓", width=20, height=18, fg_color="#10B981", hover_color="#059669",
                    font=ctk.CTkFont(size=9, weight="bold"), command=lambda b_id=bid: self.update_booking_status(b_id, "Completed")
                )
                check_btn.pack(side="left", padx=2)
                
                cancel_btn = ctk.CTkButton(
                    btn_frame, text="✗", width=20, height=18, fg_color="#EF4444", hover_color="#DC2626",
                    font=ctk.CTkFont(size=9, weight="bold"), command=lambda b_id=bid: self.update_booking_status(b_id, "Cancelled")
                )
                cancel_btn.pack(side="left", padx=2)
                
    def update_booking_status(self, booking_id, new_status):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE bookings SET status = ? WHERE id = ?;", (new_status, booking_id))
            conn.commit()
            self.refresh_bookings_list(reset_page=False)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update booking status: {e}")
        finally:
            conn.close()
            
    def generate_itineraries(self):
        # Clear scroll area
        for w in self.res_scroll.winfo_children():
            w.destroy()
            
        selected_city_str = self.p_city_dropdown.get()
        if not selected_city_str or not self.cities_data:
            return
            
        city_id = None
        for c in self.cities_data:
            if f"{c['name']} ({c['country']})" == selected_city_str:
                city_id = c["id"]
                break
                
        budget_str = self.p_budget_entry.get().strip()
        try:
            max_budget = float(budget_str)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid numeric budget.")
            return
            
        from src.itinerary_planner import generate_itinerary_proposals
        proposals = generate_itinerary_proposals(city_id, max_budget)
        
        if not proposals:
            no_lbl = ctk.CTkLabel(self.res_scroll, text="No itinerary options fit this budget.\nTry increasing budget or changing cities.", text_color="gray50")
            no_lbl.pack(pady=30)
            self.clear_visual_canvas()
            return
            
        # Select first option to plot visualization
        self.plot_cost_breakdown(proposals[0])
        
        for idx, p in enumerate(proposals):
            card = ctk.CTkFrame(self.res_scroll, corner_radius=6, fg_color=("gray90", "gray25"))
            card.pack(fill="x", pady=4, padx=2)
            
            # Title
            title_frame = ctk.CTkFrame(card, fg_color="transparent")
            title_frame.pack(fill="x", padx=12, pady=(8, 2))
            
            p_lbl = ctk.CTkLabel(title_frame, text=f"Option #{idx+1}: {p['place_name']}", font=ctk.CTkFont(size=13, weight="bold"))
            p_lbl.pack(side="left")
            
            rating_lbl = ctk.CTkLabel(title_frame, text=f"{p['rating']} ★", font=ctk.CTkFont(size=11, weight="bold"), text_color="#F59E0B")
            rating_lbl.pack(side="left", padx=10)
            
            cost_lbl = ctk.CTkLabel(title_frame, text=f"Total: ${p['total_cost']:.2f}", font=ctk.CTkFont(size=13, weight="bold"), text_color="#10B981")
            cost_lbl.pack(side="right")
            
            # Details
            details_str = f"Category: {p['category']} (Ticket: ${p['entry_fee']:.2f}) | Stay: {p['accommodation']} (${p['accommodation_cost']:.2f}) | Ride: {p['transport']} (${p['transport_cost']:.2f})"
            desc_lbl = ctk.CTkLabel(card, text=details_str, font=ctk.CTkFont(size=10), text_color="gray65", justify="left", anchor="w")
            desc_lbl.pack(anchor="w", padx=12, pady=(0, 6))
            
            # Actions
            btn_frame = ctk.CTkFrame(card, fg_color="transparent")
            btn_frame.pack(fill="x", padx=12, pady=(0, 8))
            
            view_chart_btn = ctk.CTkButton(
                btn_frame, text="📊 View Breakdown", width=100, height=22, font=ctk.CTkFont(size=10),
                fg_color="transparent", border_width=1, text_color=("gray20", "gray80"),
                command=lambda proposal=p: self.plot_cost_breakdown(proposal)
            )
            view_chart_btn.pack(side="left")
            
            book_proposal_btn = ctk.CTkButton(
                btn_frame, text="⚡ Book This Package", width=120, height=22, font=ctk.CTkFont(size=10, weight="bold"),
                fg_color="#10B981", hover_color="#059669",
                command=lambda proposal=p: self.book_itinerary_proposal(proposal)
            )
            book_proposal_btn.pack(side="right")

    def plot_cost_breakdown(self, proposal):
        self.clear_visual_canvas()
        
        plt.style.use("dark_background")
        fig, ax = plt.subplots(figsize=(4, 1.4), dpi=100)
        fig.patch.set_facecolor("#2b2b2b")
        ax.set_facecolor("#2b2b2b")
        
        labels = ["Ticket", "Hotel", "Transport"]
        sizes = [proposal["entry_fee"], proposal["accommodation_cost"], proposal["transport_cost"]]
        
        # Filter out 0 elements
        filtered_labels = []
        filtered_sizes = []
        for l, s in zip(labels, sizes):
            if s > 0:
                filtered_labels.append(l)
                filtered_sizes.append(s)
                
        if sum(filtered_sizes) > 0:
            colors = ["#EF4444", "#3B82F6", "#F59E0B"]
            ax.pie(filtered_sizes, labels=filtered_labels, autopct='%1.0f%%', colors=colors[:len(filtered_sizes)],
                   textprops={'color': 'white', 'fontsize': 8}, startangle=90,
                   wedgeprops={'edgecolor': '#2b2b2b', 'linewidth': 0.8})
            ax.axis('equal')
            ax.set_title(f"Cost Share: {proposal['place_name']}", color="white", fontsize=8, pad=2)
        else:
            ax.text(0.5, 0.5, "Free Travel Itinerary!", ha="center", color="white")
            
        fig.tight_layout()
        
        self.visual_canvas = FigureCanvasTkAgg(fig, master=self.visual_frame)
        canvas_widget = self.visual_canvas.get_tk_widget()
        canvas_widget.pack(fill="both", expand=True)
        self.visual_canvas.draw()
        plt.close(fig)
        
    def clear_visual_canvas(self):
        if self.visual_canvas:
            self.visual_canvas.get_tk_widget().destroy()
            self.visual_canvas = None
            
    def book_itinerary_proposal(self, p):
        selected_tourist_str = self.p_tourist_dropdown.get()
        if not selected_tourist_str:
            return
            
        tourist_id = None
        for t in self.tourists_data:
            if f"{t['name']} ({t['country']})" == selected_tourist_str:
                tourist_id = t["id"]
                break
                
        visit_date = (datetime.now() + timedelta(days=15)).strftime("%Y-%m-%d")
        booking_date = datetime.now().strftime("%Y-%m-%d")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO bookings (tourist_id, place_id, booking_date, visit_date, cost, status, accommodation, transport)
                VALUES (?, ?, ?, ?, ?, 'Confirmed', ?, ?);
            """, (tourist_id, p["place_id"], booking_date, visit_date, p["total_cost"], p["accommodation"], p["transport"]))
            conn.commit()
            messagebox.showinfo("Success", f"Itinerary package booked successfully!\nAttraction: {p['place_name']}\nTotal Cost: ${p['total_cost']:.2f}")
            self.refresh_bookings_list()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to book proposal: {e}")
        finally:
            conn.close()


# ==========================================
# 7. CUSTOMER REVIEWS & FEEDBACK FRAME
# ==========================================
class ReviewsFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Header
        self.title_label = ctk.CTkLabel(
            self, text="Tourist Feedback & Sentiment Feed", font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(anchor="w", pady=(0, 15))
        
        # Split Layout
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        self.container.grid_columnconfigure(0, weight=2)
        self.container.grid_columnconfigure(1, weight=3)
        self.container.grid_rowconfigure(0, weight=1)
        
        # Left Panel - Review Submission Form
        self.form_panel = ctk.CTkFrame(self.container, corner_radius=10)
        self.form_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        self.form_title = ctk.CTkLabel(
            self.form_panel, text="✍️ Write a Review", font=ctk.CTkFont(size=16, weight="bold")
        )
        self.form_title.pack(anchor="w", padx=20, pady=(20, 15))
        
        # Tourist Select
        self.tourist_lbl = ctk.CTkLabel(self.form_panel, text="Select Tourist:", font=ctk.CTkFont(size=12))
        self.tourist_lbl.pack(anchor="w", padx=20)
        self.tourist_dropdown = ctk.CTkOptionMenu(self.form_panel, values=[])
        self.tourist_dropdown.pack(fill="x", padx=20, pady=(0, 15))
        
        # Attraction Select
        self.place_lbl = ctk.CTkLabel(self.form_panel, text="Select Attraction visited:", font=ctk.CTkFont(size=12))
        self.place_lbl.pack(anchor="w", padx=20)
        self.place_dropdown = ctk.CTkOptionMenu(self.form_panel, values=[])
        self.place_dropdown.pack(fill="x", padx=20, pady=(0, 15))
        
        # Rating Select
        self.rating_lbl = ctk.CTkLabel(self.form_panel, text="Rating score (1 to 5 stars):", font=ctk.CTkFont(size=12))
        self.rating_lbl.pack(anchor="w", padx=20)
        self.rating_val = ctk.CTkSegmentedButton(self.form_panel, values=["1 ★", "2 ★", "3 ★", "4 ★", "5 ★"])
        self.rating_val.pack(fill="x", padx=20, pady=(0, 15))
        self.rating_val.set("5 ★")
        
        # Review text
        self.text_lbl = ctk.CTkLabel(self.form_panel, text="Review Comments:", font=ctk.CTkFont(size=12))
        self.text_lbl.pack(anchor="w", padx=20)
        self.review_text = ctk.CTkTextbox(self.form_panel, height=120, wrap="word", fg_color=("gray95", "gray20"))
        self.review_text.pack(fill="x", padx=20, pady=(0, 15))
        
        # Submit
        self.submit_btn = ctk.CTkButton(
            self.form_panel, text="Publish Review", fg_color="#10B981", hover_color="#059669",
            font=ctk.CTkFont(weight="bold"), command=self.submit_review
        )
        self.submit_btn.pack(fill="x", padx=20, pady=(0, 20))
        
        # Right Panel - Live Feedback Feed
        self.feed_panel = ctk.CTkFrame(self.container, corner_radius=10)
        self.feed_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        self.feed_title = ctk.CTkLabel(
            self.feed_panel, text="💬 Live Visitor Feedback Feed", font=ctk.CTkFont(size=16, weight="bold")
        )
        self.feed_title.pack(anchor="w", padx=20, pady=(15, 10))
        
        self.feed_scroll = ctk.CTkScrollableFrame(self.feed_panel, fg_color="transparent")
        self.feed_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Cache variables
        self.tourists_data = []
        self.places_data = []
        
    def refresh(self):
        self.load_dropdown_data()
        self.refresh_feed()
        
    def load_dropdown_data(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Load tourists
        cursor.execute("SELECT id, name, country FROM tourists ORDER BY name ASC;")
        self.tourists_data = cursor.fetchall()
        t_names = [f"{t['name']} ({t['country']})" for t in self.tourists_data]
        self.tourist_dropdown.configure(values=t_names)
        if t_names:
            self.tourist_dropdown.set(t_names[0])
            
        # Load places
        cursor.execute("SELECT id, name FROM places ORDER BY name ASC;")
        self.places_data = cursor.fetchall()
        p_names = [p["name"] for p in self.places_data]
        self.place_dropdown.configure(values=p_names)
        if p_names:
            self.place_dropdown.set(p_names[0])
            
        conn.close()
        
    def submit_review(self):
        selected_tourist_str = self.tourist_dropdown.get()
        selected_place_str = self.place_dropdown.get()
        
        if not selected_tourist_str or not selected_place_str:
            messagebox.showerror("Error", "Please fill in all inputs.")
            return
            
        tourist_id = None
        for t in self.tourists_data:
            if f"{t['name']} ({t['country']})" == selected_tourist_str:
                tourist_id = t["id"]
                break
                
        place_id = None
        for p in self.places_data:
            if p["name"] == selected_place_str:
                place_id = p["id"]
                break
                
        rating_str = self.rating_val.get()
        rating = int(rating_str[0]) # Take first character
        
        text = self.review_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showerror("Error", "Review comment cannot be empty.")
            return
            
        # Run Sentiment Analysis
        from src.sentiment_analyzer import analyze_sentiment
        sentiment = analyze_sentiment(text)
        
        created_at = datetime.now().strftime("%Y-%m-%d")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO reviews (tourist_id, place_id, rating, review_text, sentiment, created_at)
                VALUES (?, ?, ?, ?, ?, ?);
            """, (tourist_id, place_id, rating, text, sentiment, created_at))
            conn.commit()
            
            # Highlight sentiment to user
            sentiment_emojis = {"Positive": "😊 Positive", "Neutral": "😐 Neutral", "Negative": "😢 Negative"}
            messagebox.showinfo("Review Published", f"Review submitted successfully!\nComputed Sentiment: {sentiment_emojis.get(sentiment, sentiment)}")
            
            self.review_text.delete("1.0", tk.END)
            self.refresh_feed()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to submit review: {e}")
        finally:
            conn.close()
            
    def refresh_feed(self):
        for w in self.feed_scroll.winfo_children():
            w.destroy()
            
        from src.analyzer import get_recent_reviews
        reviews = get_recent_reviews(limit=18)
        
        if not reviews:
            no_lbl = ctk.CTkLabel(self.feed_scroll, text="No reviews generated yet.", text_color="gray50")
            no_lbl.pack(pady=20)
            return
            
        sentiment_colors = {
            "Positive": "#10B981",
            "Neutral": "#F59E0B",
            "Negative": "#EF4444"
        }
        
        for r in reviews:
            card = ctk.CTkFrame(self.feed_scroll, corner_radius=6, fg_color=("gray90", "gray25"))
            card.pack(fill="x", pady=4, padx=2)
            
            # Header
            header_frame = ctk.CTkFrame(card, fg_color="transparent")
            header_frame.pack(fill="x", padx=12, pady=(8, 2))
            
            title_lbl = ctk.CTkLabel(
                header_frame, text=f"{r['tourist_name']} ➔ {r['place_name']} ({r['city_name']})",
                font=ctk.CTkFont(size=12, weight="bold")
            )
            title_lbl.pack(side="left")
            
            # Rating stars
            stars = "★" * r["rating"] + "☆" * (5 - r["rating"])
            stars_lbl = ctk.CTkLabel(header_frame, text=stars, font=ctk.CTkFont(size=11), text_color="#F59E0B")
            stars_lbl.pack(side="right")
            
            # Body text
            text_lbl = ctk.CTkLabel(
                card, text=r["review_text"], font=ctk.CTkFont(size=11),
                justify="left", anchor="w", wraplength=450
            )
            text_lbl.pack(anchor="w", padx=12, pady=(0, 6))
            
            # Footer / Sentiment tag
            footer_frame = ctk.CTkFrame(card, fg_color="transparent")
            footer_frame.pack(fill="x", padx=12, pady=(0, 8))
            
            date_lbl = ctk.CTkLabel(footer_frame, text=r["created_at"], font=ctk.CTkFont(size=9), text_color="gray50")
            date_lbl.pack(side="left")
            
            color = sentiment_colors.get(r["sentiment"], "#3B82F6")
            badge = ctk.CTkLabel(
                footer_frame, text=r["sentiment"].upper(), font=ctk.CTkFont(size=8, weight="bold"),
                text_color=color, fg_color="transparent", corner_radius=4
            )
            badge.pack(side="right")


if __name__ == "__main__":
    app = TourismAnalyzerApp()
    app.mainloop()
