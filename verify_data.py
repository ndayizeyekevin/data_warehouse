from sqlalchemy import create_engine, text
import pandas as pd

mysql_uri = "mysql+mysqlconnector://root:@localhost:3306/water_utility_dw"
engine = create_engine(mysql_uri)

with engine.begin() as conn:
    # Get record counts for all tables
    print("=" * 60)
    print("DATA WAREHOUSE VERIFICATION - RECORD COUNTS")
    print("=" * 60)
    
    tables = ['dim_date', 'dim_customer', 'dim_meter', 'dim_location', 'dim_read_type', 'fact_meter_reading']
    
    for table in tables:
        result = conn.execute(text(f"SELECT COUNT(*) as cnt FROM {table};"))
        count = result.fetchone()[0]
        print(f"{table:30} | {count:>10,} records")
    
    print("\n" + "=" * 60)
    print("DATA QUALITY METRICS")
    print("=" * 60)
    
    # Anomaly detection results
    result = conn.execute(text("""
        SELECT 
            COUNT(*) as total_readings,
            SUM(is_anomaly) as anomalies,
            ROUND(100.0 * SUM(is_anomaly) / COUNT(*), 2) as anomaly_percentage
        FROM fact_meter_reading;
    """))
    row = result.fetchone()
    print(f"Total Readings:           {row[0]:>10,}")
    print(f"Anomalies Detected:       {row[1]:>10,}")
    print(f"Anomaly Rate:             {row[2]:>10.2f}%")
    
    # Date range
    result = conn.execute(text("""
        SELECT 
            MIN(DATE(reading_ts)) as start_date,
            MAX(DATE(reading_ts)) as end_date
        FROM fact_meter_reading;
    """))
    row = result.fetchone()
    print(f"\nDate Range:               {row[0]} to {row[1]}")
    
    # Consumption stats
    result = conn.execute(text("""
        SELECT 
            COUNT(DISTINCT meter_id) as unique_meters,
            COUNT(DISTINCT customer_id) as unique_customers,
            ROUND(AVG(consumption_m3), 3) as avg_consumption,
            MIN(consumption_m3) as min_consumption,
            MAX(consumption_m3) as max_consumption
        FROM fact_meter_reading;
    """))
    row = result.fetchone()
    print(f"\nUnique Meters:            {row[0]:>10,}")
    print(f"Unique Customers:         {row[1]:>10,}")
    print(f"Avg Consumption (m³):     {row[2]:>10.3f}")
    print(f"Min Consumption (m³):     {row[3]:>10.3f}")
    print(f"Max Consumption (m³):     {row[4]:>10.3f}")
    
    # Read type distribution
    print("\n" + "=" * 60)
    print("READ TYPE DISTRIBUTION")
    print("=" * 60)
    result = conn.execute(text("""
        SELECT 
            rt.read_type_desc,
            COUNT(*) as count,
            ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_meter_reading), 2) as percentage
        FROM fact_meter_reading fr
        LEFT JOIN dim_read_type rt ON fr.read_type_id = rt.read_type_id
        GROUP BY rt.read_type_id, rt.read_type_desc
        ORDER BY count DESC;
    """))
    for row in result.fetchall():
        print(f"{row[0]:15} | {row[1]:>10,} records ({row[2]:>6.2f}%)")
    
    print("\n" + "=" * 60)

