# High-Volume Identity Authentication ETL & Anomaly Pipeline
End-to-end Data Engineering pipeline built with **Python, PySpark, and MySQL** to simulate, clean, and analyze 1,000,000+ biometric and demographic authentication logs.

## Architecture
1. **Data Generation (`scripts/1_generate_data.py`):** Simulates 1,005,000 authentication records with injected duplicates and null anomalies.
2. **Big Data ETL (`scripts/2_etl_pyspark.py`):** Uses PySpark to deduplicate records, standardize timestamps, handle missing device IDs, write partitioned Parquet files, and load 1M clean rows into a MySQL Star Schema.
3. **Anomaly Analytics (`scripts/3_analytics.sql`):** Uses SQL Window Functions (`LAG`) and composite indexing to detect high-failure devices and sudden hourly regional failure spikes.
## 📊 Interactive Analytics Dashboard
![UIDAI Analytics Dashboard](dashboard_preview.png)