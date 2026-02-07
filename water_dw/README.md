Water Utility Data Warehouse — Austin (synthetic)

Overview
- This project generates realistic synthetic water meter readings, cleans and transforms them, then loads into a MySQL data warehouse following a star schema (date, customer, meter, location dims + fact_meter_reading).

Quick start
1. Create a MySQL database (e.g., water_dw) and a user with privileges.
2. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

3. Create schema in MySQL:

```bash
mysql -u root -p water_dw < mysql_schema.sql
```

4. Generate sample data (example: 500 customers, 365 days):

```bash
python generate_data.py --customers 500 --days 365 --out data
```

5. Run ETL to clean & load into MySQL:

```bash
python etl_load_mysql.py --csv data/readings.csv --mysql-uri "mysql+mysqlconnector://user:pass@localhost:3306/water_dw"
```

Notes
- If you don't have MySQL locally, use Docker:

```bash
docker run --name mysql -e MYSQL_ROOT_PASSWORD=pass -e MYSQL_DATABASE=water_dw -p 3306:3306 -d mysql:8
```
