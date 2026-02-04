"""
Script to download FHV (For-Hire Vehicle) taxi data for 2019
This data is needed for Question 6 of the homework
"""

import os
import duckdb
import requests
from pathlib import Path

# Create FHV data directory
data_dir = Path("data/fhv")
data_dir.mkdir(parents=True, exist_ok=True)

# Base URL for FHV data
base_url = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/fhv"

# Download all months of 2019
for month in range(1, 13):
    csv_gz_filename = f"fhv_tripdata_2019-{month:02d}.csv.gz"
    parquet_filename = f"fhv_tripdata_2019-{month:02d}.parquet"
    url = f"{base_url}/{csv_gz_filename}"
    csv_gz_path = data_dir / csv_gz_filename
    parquet_path = data_dir / parquet_filename
    
    if parquet_path.exists():
        print(f"✓ {parquet_filename} already exists, skipping...")
        continue
    
    print(f"Downloading {csv_gz_filename}...", end=" ")
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(csv_gz_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        file_size_mb = csv_gz_path.stat().st_size / (1024 * 1024)
        print(f"✓ ({file_size_mb:.1f} MB)")
        
        # Convert to Parquet
        print(f"Converting to Parquet...", end=" ")
        con = duckdb.connect()
        con.execute(f"""
            COPY (SELECT * FROM read_csv_auto('{csv_gz_path}'))
            TO '{parquet_path}' (FORMAT PARQUET)
        """)
        con.close()
        
        # Remove CSV.gz to save space
        csv_gz_path.unlink()
        print(f"✓ Done")
        
    except Exception as e:
        print(f"✗ Error: {e}")

print("\nDone! FHV data downloaded to data/fhv/")
print("\nNext steps:")
print("1. Load into DuckDB: uv run python -c \"import duckdb; con = duckdb.connect('taxi_rides_ny.duckdb'); con.execute('CREATE SCHEMA IF NOT EXISTS prod'); con.execute(\\\"CREATE OR REPLACE TABLE prod.fhv_tripdata AS SELECT * FROM read_parquet('data/fhv/*.parquet', union_by_name=true)\\\"); con.close()\"")
print("2. Build dbt model: uv run dbt build --select stg_fhv_tripdata --target prod")
