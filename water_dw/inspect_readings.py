import pandas as pd

path = '../data/readings.csv'
print('Reading:', path)
df = pd.read_csv(path, parse_dates=['reading_ts'])
print('Rows:', len(df))
print('Date range:', df['reading_ts'].min(), 'to', df['reading_ts'].max())
print('\nConsumption stats:')
print(df['consumption_m3'].describe())

print('\nTop 5 meters by total consumption:')
print(df.groupby('meter_id')['consumption_m3'].sum().sort_values(ascending=False).head())

print('\nSample rows:')
print(df.head(10).to_string(index=False))
