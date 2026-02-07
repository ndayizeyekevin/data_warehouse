-- MySQL schema for Water Utility Data Warehouse

CREATE TABLE IF NOT EXISTS dim_date (
  date_key INT PRIMARY KEY,
  date DATE NOT NULL,
  year SMALLINT,
  month TINYINT,
  day TINYINT,
  day_of_week TINYINT,
  is_weekend TINYINT
);

CREATE TABLE IF NOT EXISTS dim_customer (
  customer_id INT PRIMARY KEY,
  customer_name VARCHAR(200),
  address VARCHAR(300),
  city VARCHAR(100),
  region VARCHAR(100),
  customer_type VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS dim_meter (
  meter_id INT PRIMARY KEY,
  customer_id INT,
  meter_install_date DATE,
  meter_type VARCHAR(50),
  location_id INT
);

CREATE TABLE IF NOT EXISTS dim_location (
  location_id INT PRIMARY KEY,
  city VARCHAR(100),
  region VARCHAR(100),
  zone VARCHAR(50),
  latitude DECIMAL(9,6),
  longitude DECIMAL(9,6)
);

CREATE TABLE IF NOT EXISTS dim_read_type (
  read_type_id TINYINT PRIMARY KEY,
  read_type_desc VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS fact_meter_reading (
  reading_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  meter_id INT NOT NULL,
  customer_id INT,
  date_key INT NOT NULL,
  reading_ts DATETIME NOT NULL,
  consumption_m3 DECIMAL(10,3) NOT NULL,
  reading_value DECIMAL(10,3),
  billing_amount DECIMAL(12,2),
  is_anomaly TINYINT DEFAULT 0,
  read_type_id TINYINT,
  INDEX (meter_id),
  INDEX (customer_id),
  INDEX (date_key)
);
