from sqlalchemy import create_engine, text

mysql_uri = "mysql+mysqlconnector://root:@localhost:3306/water_utility_dw"
engine = create_engine(mysql_uri)

# Read and execute schema
with open('water_dw/mysql_schema.sql', 'r') as f:
    schema = f.read()

with engine.begin() as conn:
    # Split by ; and execute each statement
    statements = [s.strip() for s in schema.split(';') if s.strip()]
    for stmt in statements:
        print(f"Executing: {stmt[:50]}...")
        conn.execute(text(stmt))
    
    # Verify tables created
    result = conn.execute(text("SHOW TABLES;"))
    tables = result.fetchall()
    print(f"\nCreated tables: {[t[0] for t in tables]}")
    
    # Check fact_meter_reading structure
    result = conn.execute(text("DESCRIBE fact_meter_reading;"))
    cols = result.fetchall()
    print(f"\nfact_meter_reading columns: {[c[0] for c in cols]}")

print("\nSchema loaded successfully!")
