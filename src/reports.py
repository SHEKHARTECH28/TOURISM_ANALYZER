import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from src.analyzer import get_kpi_metrics, get_popular_places, get_revenue_by_city, get_sentiment_stats
from src.ai_insights import generate_ai_insights

# Output reports directory
REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")

def generate_pdf_report(filename="tourism_analysis_report.pdf"):
    """Compile database metrics, tables, and AI insights into a professional PDF report."""
    os.makedirs(REPORTS_DIR, exist_ok=True)
    pdf_path = os.path.join(REPORTS_DIR, filename)
    
    # 1. Fetch data
    kpis = get_kpi_metrics()
    popular = get_popular_places(limit=6)
    city_revenue = get_revenue_by_city()
    insights = generate_ai_insights()
    
    # 2. Document Setup
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40
    )
    
    story = []
    
    # 3. Styles setup
    styles = getSampleStyleSheet()
    
    # Custom colors
    PRIMARY_COLOR = colors.HexColor("#1A365D")  # Dark Blue
    SECONDARY_COLOR = colors.HexColor("#2B6CB0") # Medium Blue
    TEXT_COLOR = colors.HexColor("#2D3748")      # Dark Grey
    BG_LIGHT = colors.HexColor("#F7FAFC")        # Off-white
    
    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=PRIMARY_COLOR,
        alignment=1, # Center
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'ReportSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=SECONDARY_COLOR,
        alignment=1, # Center
        spaceAfter=25
    )
    
    h1_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=PRIMARY_COLOR,
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=TEXT_COLOR,
        spaceAfter=8
    )
    
    insight_title_style = ParagraphStyle(
        'InsightTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=SECONDARY_COLOR,
        spaceBefore=5,
        spaceAfter=3,
        keepWithNext=True
    )
    
    # Header & Cover Info
    story.append(Spacer(1, 15))
    story.append(Paragraph("TOURISM ANALYTICS & INSIGHTS REPORT", title_style))
    date_str = datetime.now().strftime("%B %d, %Y - %H:%M")
    story.append(Paragraph(f"Generated on {date_str} | Confidential Executive Summary", subtitle_style))
    story.append(Spacer(1, 10))
    
    # --- KPI Grid Table ---
    kpi_data = [
        [
            Paragraph("<b>Total Bookings</b>", body_style),
            Paragraph("<b>Total Revenue</b>", body_style),
            Paragraph("<b>Average Rating</b>", body_style),
            Paragraph("<b>Active Cities</b>", body_style)
        ],
        [
            Paragraph(f"{kpis['total_bookings']}", title_style),
            Paragraph(f"${kpis['total_revenue']:,}", title_style),
            Paragraph(f"{kpis['avg_rating']} / 5.0", title_style),
            Paragraph(f"{kpis['total_cities']}", title_style)
        ]
    ]
    
    kpi_table = Table(kpi_data, colWidths=[130, 130, 130, 130])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('BOX', (0,0), (-1,-1), 1.5, PRIMARY_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 20))
    
    # --- Popular Attractions Table ---
    story.append(Paragraph("Top Performing Attractions", h1_style))
    story.append(Paragraph("Attractions ranked by total visitor volume and revenue contribution:", body_style))
    
    table_header = ["Rank", "Attraction", "City", "Category", "Visits", "Revenue", "Rating"]
    table_rows = [table_header]
    for idx, p in enumerate(popular, 1):
        table_rows.append([
            str(idx),
            p["place"],
            p["city"],
            p["category"],
            str(p["bookings"]),
            f"${p['revenue']:,}",
            f"{p['rating']}★"
        ])
        
    pop_table = Table(table_rows, colWidths=[35, 125, 80, 85, 55, 80, 55])
    pop_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ALIGN', (1,1), (1,-1), 'LEFT'),  # Left align attraction name
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('BOX', (0,0), (-1,-1), 1, PRIMARY_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(pop_table)
    story.append(Spacer(1, 20))
    
    # --- City Performance Table ---
    story.append(Paragraph("City Performance Rankings", h1_style))
    
    city_header = ["City", "Total Revenue", "Completed Bookings"]
    city_rows = [city_header]
    for c in city_revenue[:5]:  # Top 5 cities
        city_rows.append([
            c["city"],
            f"${c['revenue']:,}",
            str(c["bookings"])
        ])
        
    city_table = Table(city_rows, colWidths=[180, 170, 170])
    city_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY_COLOR),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('BOX', (0,0), (-1,-1), 1, SECONDARY_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(city_table)
    story.append(PageBreak())  # Push AI Insights and Sentiment to page 2
    
    # --- Customer Sentiment & Feedback Section (Page 2) ---
    sentiment_stats = get_sentiment_stats()
    total_reviews = sum(sentiment_stats.values())
    pos_pct = round((sentiment_stats['Positive'] / total_reviews) * 100, 1) if total_reviews else 0.0
    
    story.append(Paragraph("Customer Sentiment & Feedback Analysis", h1_style))
    story.append(Paragraph(f"Analysis of {total_reviews} customer reviews left by verified travelers. The overall positive sentiment rate is currently at <b>{pos_pct}%</b>.", body_style))
    story.append(Spacer(1, 5))
    
    sentiment_data = [
        [
            Paragraph("<b>Positive Reviews</b>", body_style),
            Paragraph("<b>Neutral Reviews</b>", body_style),
            Paragraph("<b>Negative Reviews</b>", body_style)
        ],
        [
            Paragraph(f"<font color='#10B981'><b>{sentiment_stats['Positive']}</b></font>", title_style),
            Paragraph(f"<font color='#F59E0B'><b>{sentiment_stats['Neutral']}</b></font>", title_style),
            Paragraph(f"<font color='#EF4444'><b>{sentiment_stats['Negative']}</b></font>", title_style)
        ]
    ]
    sent_table = Table(sentiment_data, colWidths=[170, 170, 170])
    sent_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('BOX', (0,0), (-1,-1), 1, SECONDARY_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(sent_table)
    story.append(Spacer(1, 15))
    
    # --- AI Insights Section (Page 2) ---
    story.append(Paragraph("AI-Driven Market Insights", h1_style))
    story.append(Paragraph("Automated heuristic models analysed current tourist demographics and booking trends to yield the following strategic optimization paths:", body_style))
    story.append(Spacer(1, 10))
    
    for ins in insights:
        # Title of insight
        story.append(Paragraph(ins["title"], insight_title_style))
        # Text
        story.append(Paragraph(ins["text"], body_style))
        story.append(Spacer(1, 8))
        
    # Build Document
    doc.build(story)
    return pdf_path

if __name__ == "__main__":
    path = generate_pdf_report()
    print(f"Generated report at {path}")
