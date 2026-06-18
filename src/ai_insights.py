from datetime import datetime
from src.db_manager import get_db_connection
from src.analyzer import (
    get_revenue_by_category, get_popular_places, get_tourist_demographics, 
    get_monthly_booking_trends, get_accommodation_stats, get_transport_stats
)

def generate_ai_insights():
    """
    Generate dynamic business insights based on the SQLite database contents.
    Returns a list of structured insight dictionaries containing a title, text, and type.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    insights = []
    
    try:
        # --- Insight 1: Core Customer Segment ---
        category_data = get_revenue_by_category()
        if category_data:
            top_cat = category_data[0]
            cat_name = top_cat["category"]
            cat_revenue = top_cat["revenue"]
            cat_bookings = top_cat["bookings"]
            
            # Find the primary age group for this category
            cursor.execute("""
                SELECT 
                    CASE 
                        WHEN t.age BETWEEN 18 AND 25 THEN '18-25'
                        WHEN t.age BETWEEN 26 AND 35 THEN '26-35'
                        WHEN t.age BETWEEN 36 AND 50 THEN '36-50'
                        WHEN t.age BETWEEN 51 AND 65 THEN '51-65'
                        ELSE '66+'
                    END as age_group,
                    COUNT(*) as count
                FROM bookings b
                JOIN tourists t ON b.tourist_id = t.id
                JOIN places p ON b.place_id = p.id
                WHERE p.category = ? AND b.status != 'Cancelled'
                GROUP BY age_group
                ORDER BY count DESC
                LIMIT 1;
            """, (cat_name,))
            age_row = cursor.fetchone()
            
            age_text = ""
            if age_row:
                top_age_group = age_row["age_group"]
                age_count = age_row["count"]
                pct = round((age_count / cat_bookings) * 100, 1) if cat_bookings else 0
                age_text = f" This attraction type is highly popular among tourists aged {top_age_group}, who account for {pct}% of its visits."
                
            insights.append({
                "title": "🎯 Core Segment Focus",
                "type": "success",
                "text": f"The '{cat_name}' category is your highest-performing segment, generating a total revenue of ${cat_revenue:,} across {cat_bookings} bookings.{age_text} Action item: Allocate 40% of the digital ad spend to highlight '{cat_name}' sights to this demographic."
            })
            
        # --- Insight 2: Pricing Strategy ---
        cursor.execute("""
            SELECT p.name, p.rating, p.entry_fee, COUNT(b.id) as bookings, SUM(b.cost) as revenue
            FROM places p
            JOIN bookings b ON b.place_id = p.id
            WHERE p.rating >= 4.8 AND b.status != 'Cancelled'
            GROUP BY p.id
            ORDER BY bookings DESC
            LIMIT 2;
        """)
        top_rated = cursor.fetchall()
        if len(top_rated) >= 2:
            p1, p2 = top_rated[0], top_rated[1]
            est_boost = round((p1["revenue"] + p2["revenue"]) * 0.15, 2)
            insights.append({
                "title": "💸 Pricing & Yield Optimization",
                "type": "warning",
                "text": f"Highly-rated places '{p1['name']}' ({p1['rating']}★) and '{p2['name']}' ({p2['rating']}★) have strong booking demand. Since they are extremely popular, implementing a dynamic pricing model or a 15% entry-fee surcharge during peak season could increase net bookings revenue by an estimated ${est_boost:,} without impacting visitor volume."
            })

        # --- Insight 3: Underperforming Assets ---
        cursor.execute("""
            SELECT p.name, c.name as city_name, p.rating, COUNT(b.id) as bookings
            FROM places p
            JOIN cities c ON p.city_id = c.id
            LEFT JOIN bookings b ON b.place_id = p.id AND b.status != 'Cancelled'
            GROUP BY p.id
            ORDER BY p.rating ASC, bookings ASC
            LIMIT 1;
        """)
        underperformer = cursor.fetchone()
        if underperformer:
            insights.append({
                "title": "⚠️ Underperforming Attraction Audit",
                "type": "danger",
                "text": f"'{underperformer['name']}' in {underperformer['city_name']} currently shows an average rating of {underperformer['rating']}★ and has recorded only {underperformer['bookings']} bookings. We recommend auditing recent visitor reviews to address structural or service complaints, and bundle it with high-demand activities (like a city pass) to recover ticket sales."
            })

        # --- Insight 4: Travel Preferences ---
        accom_stats = get_accommodation_stats()
        trans_stats = get_transport_stats()
        if accom_stats and trans_stats:
            top_accom = accom_stats[0]
            top_trans = trans_stats[0]
            insights.append({
                "title": "🏨 Travel Preferences Analysis",
                "type": "info",
                "text": f"Based on booking details, '{top_accom['type']}' lodging is the leading accommodation choice (representing {top_accom['count']} bookings), while '{top_trans['type']}' is the most popular mode of transport ({top_trans['count']} bookings). Action: Partner with top-rated local '{top_accom['type']}' providers and '{top_trans['type']}' networks to bundle travel passes, lowering tourist friction and boosting total ticket margins."
            })

        # --- Insight 5: Nationalities & Localization ---
        demographics = get_tourist_demographics()
        top_countries = demographics.get("top_countries", [])
        if len(top_countries) >= 2:
            c1, c2 = top_countries[0], top_countries[1]
            cursor.execute("SELECT COUNT(*) FROM tourists;")
            total_tourists = cursor.fetchone()[0] or 1
            pct_countries = round(((c1["count"] + c2["count"]) / total_tourists) * 100, 1)
            insights.append({
                "title": "🌍 Regional Marketing Strategy",
                "type": "info",
                "text": f"Tourists from {c1['country']} and {c2['country']} represent a significant block, comprising {pct_countries}% of your total unique visitors. Localizing reservation websites, offering audio guides in their native languages, and running localized social media campaigns in these regions can significantly improve booking conversions."
            })

        # --- Insight 6: Seasonal Promotion Cycles ---
        trends = get_monthly_booking_trends()
        if len(trends) >= 3:
            sorted_trends = sorted(trends, key=lambda x: x["bookings"], reverse=True)
            peak_month = sorted_trends[0]
            low_month = sorted_trends[-1]
            
            def format_month(month_str):
                try:
                    dt = datetime.strptime(month_str, "%Y-%m")
                    return dt.strftime("%B %Y")
                except:
                    return month_str
            
            insights.append({
                "title": "📅 Seasonal Revenue Balancing",
                "type": "info",
                "text": f"Booking volume peaks in {format_month(peak_month['month'])} ({peak_month['bookings']} bookings, ${peak_month['revenue']:,} revenue) and bottoms out in {format_month(low_month['month'])} ({low_month['bookings']} bookings, ${low_month['revenue']:,} revenue). To balance cash flow, trigger early-bird booking discounts and corporate package partnerships 60 days prior to the {format_month(low_month['month'])} low period."
            })

        # --- Insight 7: Customer Sentiment Analysis ---
        from src.analyzer import get_sentiment_stats
        sent_stats = get_sentiment_stats()
        total_s = sum(sent_stats.values())
        if total_s > 0:
            pos_ratio = round((sent_stats["Positive"] / total_s) * 100, 1)
            neg_ratio = round((sent_stats["Negative"] / total_s) * 100, 1)
            
            if neg_ratio > 25.0:
                insights.append({
                    "title": "⚠️ Customer Sentiment Alert",
                    "type": "danger",
                    "text": f"Negative visitor reviews have reached {neg_ratio}% of total feedback ({sent_stats['Negative']} negative comments out of {total_s} total reviews). Action: Prioritize auditing attractions with negative sentiment labels to fix customer pain points immediately."
                })
            else:
                insights.append({
                    "title": "🌟 High Customer Satisfaction",
                    "type": "success",
                    "text": f"Overall visitor satisfaction is strong, with {pos_ratio}% positive reviews ({sent_stats['Positive']} out of {total_s} total). Action: Capitalize on this positive feedback in regional marketing campaigns to attract new demographics."
                })

    except Exception as e:
        print(f"Error generating AI insights: {e}")
        insights.append({
            "title": "🤖 System Insight Error",
            "type": "danger",
            "text": "Failed to analyze database trends. Ensure you have seeded the database before checking insights."
        })
        
    finally:
        conn.close()
        
    return insights
