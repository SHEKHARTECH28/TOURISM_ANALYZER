 ✈️ Tourism Analytics & Itinerary Planner Pro

A state-of-the-art Python Desktop Application for analyzing tourism data, generating predictive forecasts, planning itineraries, and extracting AI-driven heuristics insights. Built with **CustomTkinter** for a dark-themed visual experience and backed by an SQLite relational database.

---

## 🌟 Key Features

*   **📊 Executive Analytics Dashboard**: Real-time KPI tracking for total revenue, active bookings, overall satisfaction rating, and regional city participation.
*   **🔮 Predictive Forecasting**: Integrated moving-average projection models showing a 3-month forecast of booking volumes and revenue trends.
*   **🤖 AI Heuristics Engine**: An automated diagnostic system generating structured optimization cards covering target demographics, pricing yields, asset performance, and seasonal trends.
*   **🗺️ Budget-Based Itinerary Planner**: Smart single-day and multi-stop packages created dynamically based on traveler profile, budget limits, and category preferences.
*   **🌦️ Live Weather & Wikipedia Integration**: Real-time forecast checks using the **Open-Meteo API** and Wikipedia summaries via **MediaWiki** for destination details.
*   **💬 Lexicon-Based Sentiment Analysis**: Real-time scoring (Positive, Neutral, Negative) of traveler reviews to pinpoint customer satisfaction levels.
*   **📄 PDF Report Generator**: Exports customized, publication-quality executive summary reports with ReportLab.

---

## 📁 Project Structure

The project has been architected using clean, modular principles:

```text
tourism_analyzer/
│
├── data/                       # Contains SQLite database files
│   └── tourism.db              # Populated SQLite database
│
├── exports/                    # Directory for exported report templates
│
├── reports/                    # Generated analytical PDF files
│
├── src/                        # Main Source Code
│   ├── ai_insights.py          # AI Heuristics/Insights Generator
│   ├── analyzer.py             # Custom Analytical queries and forecast logic
│   ├── db_manager.py           # Database connection, schemas, and cleanups
│   ├── gui.py                  # Core CustomTkinter Desktop Application
│   ├── itinerary_planner.py    # Budget-based travel packages creator
│   ├── mock_data_generator.py  # Faker-powered database seeder
│   ├── reports.py              # ReportLab PDF report generation utilities
│   ├── sentiment_analyzer.py   # Lexicon-based user feedback analyzer
│   ├── weather_api.py          # Open-Meteo weather API integration
│   └── wiki_api.py             # MediaWiki Wikipedia lookup utility
│
├── .venv/                      # Python virtual environment
├── check_env.py                # Environment information script
├── main.py                     # Main application entry point
├── verify.py                   # Automated testing suite
└── README.md                   # Project documentation
```

---

## ⚙️ Tech Stack & Dependencies

*   **Language**: Python 3.8+
*   **GUI Framework**: `customtkinter` (Modern Tkinter Wrapper)
*   **Plotting**: `matplotlib` (Embedded Tkinter Canvas charts)
*   **Database**: SQLite (`sqlite3`)
*   **Mocking Utilities**: `faker` (Used for name and profile simulation)
*   **Reporting**: `reportlab` (Dynamically created PDF documents)
*   **API Client**: `requests` (For remote weather and Wikipedia checks)

---

## 🚀 Installation & Setup

1.  **Clone the Repository**:
    ```bash
    git clone <repository_url>
    cd tourism_analyzer
    ```

2.  **Activate the Virtual Environment** (Windows):
    ```powershell
    .venv\Scripts\activate
    ```

3.  **Install Required Dependencies**:
    ```bash
    pip install customtkinter matplotlib faker reportlab requests
    ```

---

## 🎮 Running the Application

To seed the database with mock data and launch the CustomTkinter desktop environment, execute:

```bash
python main.py
```

*Note: On startup, the application verifies the database structure. If the database is empty, it automatically seeds 23 global cities, 49+ tourist places, and default mock transactions.*

---

## 🧪 System Verification & Tests

To execute the automated verification suite, which validates the database schema, seeding, live APIs, analytics engines, sentiment scorer, and PDF generators, run:

```bash
python verify.py
```

### Verification Suite Outputs:
*   **Schema Update**: Validates that all tables (`cities`, `places`, `tourists`, `bookings`, `reviews`) are active.
*   **Expanded Seeding**: Confirms the insertion of 23 global cities and attractions.
*   **Live APIs**: Tests connection to Open-Meteo and MediaWiki.
*   **Analytics & Forecasting**: Runs test forecasts and filters.
*   **AI Heuristics Engine**: Evaluates the generation of cards.
*   **PDF Exporter**: Outputs a test report to the `reports` directory.

---

## 🛢️ Database Schema Details

The database is built on a robust SQLite relational schema:

```mermaid
erDiagram
    cities ||--o{ places : contains
    tourists ||--o{ bookings : places
    places ||--o{ bookings : booked
    tourists ||--o{ reviews : writes
    places ||--o{ reviews : reviewed

    cities {
        integer id PK
        text name
        text country
        text description
        integer population
        text climate
    }
    places {
        integer id PK
        integer city_id FK
        text name
        text description
        text category
        real entry_fee
        real rating
    }
    tourists {
        integer id PK
        text name
        integer age
        text gender
        text country
    }
    bookings {
        integer id PK
        integer tourist_id FK
        integer place_id FK
        text booking_date
        text visit_date
        real cost
        text status
        text accommodation
        text transport
    }
    reviews {
        integer id PK
        integer tourist_id FK
        integer place_id FK
        integer rating
        text review_text
        text sentiment
        text created_at
    }
```
