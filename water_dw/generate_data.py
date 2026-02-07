"""Generate synthetic Austin-like water meter data.
Produces: data/customers.csv, data/meters.csv, data/readings.csv
"""
import argparse
import random
from datetime import datetime, timedelta
import os
import csv
from faker import Faker
import numpy as np

fake = Faker()

def gen_customers(n):
    customers = []
    for cid in range(1, n+1):
        customers.append({
            'customer_id': cid,
            'customer_name': fake.name(),
            'address': fake.street_address(),
            'city': fake.city(),
            'region': fake.state(),
            'customer_type': random.choice(['residential','commercial','industrial'])
        })
    return customers


def gen_meters(customers):
    meters = []
    mid = 1
    for c in customers:
        # each customer gets 1 meter (simpler)
        meters.append({
            'meter_id': mid,
            'customer_id': c['customer_id'],
            'meter_install_date': fake.date_between(start_date='-10y', end_date='today').isoformat(),
            'meter_type': random.choice(['analog','smart']),
            'location_id': random.randint(1, 50)
        })
        mid += 1
    return meters


def gen_readings(meters, start_date, days, out_dir):
    readings_file = os.path.join(out_dir, 'readings.csv')
    os.makedirs(out_dir, exist_ok=True)
    start = datetime.strptime(start_date, '%Y-%m-%d')
    with open(readings_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['meter_id','customer_id','reading_ts','consumption_m3','reading_value','read_type'])
        for day in range(days):
            dt = start + timedelta(days=day)
            # simulate diurnal pattern via random daily consumption per customer
            for m in meters:
                base = 1.5 if m['meter_id'] % 10 else 8.0  # some large customers
                variation = np.random.normal(loc=0.0, scale=0.5)
                cons = max(0.01, base + variation)
                # introduce occasional missing/estimated readings
                if random.random() < 0.005:
                    # missing reading: skip or write null
                    continue
                read_type = random.choices(['actual','estimated'], weights=[0.98,0.02])[0]
                reading_ts = dt.strftime('%Y-%m-%d 00:00:00')
                writer.writerow([m['meter_id'], m['customer_id'], reading_ts, round(cons,3), round(cons*100,3), read_type])
    return readings_file


def write_csv(path, rows, fieldnames):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--customers', type=int, default=200, help='number of customers')
    p.add_argument('--days', type=int, default=365, help='number of days to generate')
    p.add_argument('--start', type=str, default=(datetime.today()-timedelta(days=365)).strftime('%Y-%m-%d'))
    p.add_argument('--out', type=str, default='data', help='output directory')
    args = p.parse_args()

    customers = gen_customers(args.customers)
    meters = gen_meters(customers)

    write_csv(os.path.join(args.out, 'customers.csv'), customers, ['customer_id','customer_name','address','city','region','customer_type'])
    write_csv(os.path.join(args.out, 'meters.csv'), meters, ['meter_id','customer_id','meter_install_date','meter_type','location_id'])
    readings_file = gen_readings(meters, args.start, args.days, args.out)
    print('Generated:', readings_file)
