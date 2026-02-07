"""ETL script: clean readings CSV and load dimensions + fact into MySQL.
Usage example:
python etl_load_mysql.py --csv data/readings.csv --mysql-uri "mysql+mysqlconnector://user:pass@localhost:3306/water_dw"
"""
import argparse
import pandas as pd
from sqlalchemy import create_engine, text
import os
from datetime import datetime


def clean_readings(df):
    # parse timestamps
    df['reading_ts'] = pd.to_datetime(df['reading_ts'], errors='coerce')
    # drop rows without timestamp or meter_id
    df = df.dropna(subset=['reading_ts','meter_id'])
    # ensure numeric consumption
    df['consumption_m3'] = pd.to_numeric(df['consumption_m3'], errors='coerce')
    # drop negative or zero
    df = df[df['consumption_m3'] > 0]
    # remove duplicates
    df = df.drop_duplicates(subset=['meter_id','reading_ts'])
    # create date_key YYYYMMDD
    df['date_key'] = df['reading_ts'].dt.strftime('%Y%m%d').astype(int)
    # flag anomalies (simple rule: consumption > mean+4*std per meter)
    def flag_anomalies(group):
        mean = group['consumption_m3'].mean()
        std = group['consumption_m3'].std()
        thresh = mean + 4*(std if pd.notnull(std) else 0)
        group['is_anomaly'] = (group['consumption_m3'] > thresh).astype(int)
        return group
    df = df.groupby('meter_id', group_keys=False).apply(flag_anomalies)
    # normalize read type
    df['read_type'] = df['read_type'].fillna('actual')
    return df


def load_into_mysql(df, customers_csv, meters_csv, mysql_uri):
    engine = create_engine(mysql_uri)
    with engine.begin() as conn:
        # load dim_date
        dates = pd.DataFrame({'date': pd.to_datetime(df['reading_ts'].dt.date).unique()})
        dates['date_key'] = dates['date'].dt.strftime('%Y%m%d').astype(int)
        dates['year'] = dates['date'].dt.year
        dates['month'] = dates['date'].dt.month
        dates['day'] = dates['date'].dt.day
        dates['day_of_week'] = dates['date'].dt.dayofweek
        dates['is_weekend'] = dates['day_of_week'].isin([5,6]).astype(int)
        dates = dates[['date_key','date','year','month','day','day_of_week','is_weekend']]
        dates.to_sql('dim_date', conn, if_exists='append', index=False)

        # load dim_customer and dim_meter
        cust = pd.read_csv(customers_csv)
        cust.to_sql('dim_customer', conn, if_exists='append', index=False)
        meters = pd.read_csv(meters_csv)
        meters.to_sql('dim_meter', conn, if_exists='append', index=False)

        # read_type dim
        read_type = pd.DataFrame({'read_type_id':[1,2],'read_type_desc':['actual','estimated']})
        read_type.to_sql('dim_read_type', conn, if_exists='append', index=False)

        # finally load fact
        fact = df[['meter_id','customer_id','date_key','reading_ts','consumption_m3','reading_value','is_anomaly']].copy()
        # map read_type to id
        fact['read_type_id'] = df['read_type'].map({'actual':1,'estimated':2}).fillna(1).astype(int)
        fact.to_sql('fact_meter_reading', conn, if_exists='append', index=False, chunksize=5000)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--csv', required=True, help='readings CSV path')
    p.add_argument('--customers', default='data/customers.csv')
    p.add_argument('--meters', default='data/meters.csv')
    p.add_argument('--mysql-uri', required=True, help='SQLAlchemy MySQL URI')
    args = p.parse_args()

    if not os.path.exists(args.csv):
        raise SystemExit('CSV not found: ' + args.csv)

    df = pd.read_csv(args.csv)
    df = clean_readings(df)
    load_into_mysql(df, args.customers, args.meters, args.mysql_uri)
    print('ETL complete — loaded into MySQL')
