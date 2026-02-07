import os
from sqlalchemy import create_engine
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configuration
MYSQL_URI = "mysql+mysqlconnector://root:@localhost:3306/water_utility_dw"
OUT_DIR = "outputs/plots"
os.makedirs(OUT_DIR, exist_ok=True)

# Create DB engine
engine = create_engine(MYSQL_URI)

sns.set(style='whitegrid')
plt.rcParams['figure.dpi'] = 150

def daily_avg_consumption():
    q = """
    SELECT DATE(reading_ts) AS day, AVG(consumption_m3) AS avg_m3
    FROM fact_meter_reading
    GROUP BY DATE(reading_ts)
    ORDER BY day;
    """
    df = pd.read_sql(q, engine)
    df['day'] = pd.to_datetime(df['day'])
    plt.figure(figsize=(10,4))
    sns.lineplot(data=df, x='day', y='avg_m3')
    plt.title('Daily Average Consumption (m³)')
    plt.xlabel('Date')
    plt.ylabel('Avg Consumption (m³)')
    plt.tight_layout()
    out = os.path.join(OUT_DIR, 'daily_avg_consumption.png')
    plt.savefig(out)
    plt.close()
    print('Saved:', out)

def consumption_histogram():
    q = "SELECT consumption_m3 FROM fact_meter_reading;"
    df = pd.read_sql(q, engine)
    plt.figure(figsize=(8,4))
    sns.histplot(df['consumption_m3'], bins=50, kde=True)
    plt.title('Distribution of Consumption (m³)')
    plt.xlabel('Consumption (m³)')
    plt.ylabel('Count')
    plt.tight_layout()
    out = os.path.join(OUT_DIR, 'consumption_distribution.png')
    plt.savefig(out)
    plt.close()
    print('Saved:', out)

def anomalies_over_time():
    q = """
    SELECT DATE(reading_ts) AS day, SUM(is_anomaly) AS anomalies
    FROM fact_meter_reading
    GROUP BY DATE(reading_ts)
    ORDER BY day;
    """
    df = pd.read_sql(q, engine)
    df['day'] = pd.to_datetime(df['day'])
    plt.figure(figsize=(10,3))
    sns.barplot(data=df, x='day', y='anomalies', color='salmon')
    plt.xticks(rotation=45)
    plt.title('Anomalies Per Day')
    plt.xlabel('Date')
    plt.ylabel('Anomaly Count')
    plt.tight_layout()
    out = os.path.join(OUT_DIR, 'anomalies_per_day.png')
    plt.savefig(out)
    plt.close()
    print('Saved:', out)

def read_type_distribution():
    q = """
    SELECT rt.read_type_desc AS read_type, COUNT(*) AS cnt
    FROM fact_meter_reading fr
    LEFT JOIN dim_read_type rt ON fr.read_type_id = rt.read_type_id
    GROUP BY rt.read_type_id, rt.read_type_desc
    ORDER BY cnt DESC;
    """
    df = pd.read_sql(q, engine)
    plt.figure(figsize=(6,4))
    sns.barplot(data=df, x='read_type', y='cnt', palette='muted')
    plt.title('Read Type Distribution')
    plt.xlabel('Read Type')
    plt.ylabel('Count')
    plt.tight_layout()
    out = os.path.join(OUT_DIR, 'read_type_distribution.png')
    plt.savefig(out)
    plt.close()
    print('Saved:', out)

if __name__ == '__main__':
    print('Generating visualizations...')
    daily_avg_consumption()
    consumption_histogram()
    anomalies_over_time()
    read_type_distribution()
    print('\nAll plots saved in:', os.path.abspath(OUT_DIR))
