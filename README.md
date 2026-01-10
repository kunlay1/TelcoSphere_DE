TelcoSphere: End-to-End Data Engineering Platform

📌 Project Overview

TelcoSphere is a modern, scalable data platform designed for a mid-sized telecommunications company. This project transitions the organization from manual, spreadsheet-based data logging to a robust Data Lakehouse architecture.

The platform ingests over 100,000+ daily usage records, processes them through a multi-layer ETL pipeline (Bronze --> Silver --> Gold), and loads them into a Star Schema Data Warehouse (PostgreSQL) to enable high-performance analytics on customer churn, revenue, and regional performance.

🏗 Architecture

This project implements the Medallion Architecture to ensure data quality and traceability.

The Layers

Bronze (Raw): Ingestion of raw CSV files containing synthetic customer, plan, subscription, and usage data.

Silver (Cleaned): Data is cleaned, typed, and converted into Parquet format for efficient storage and faster querying.

Gold (Curated): Business logic is applied (e.g., Revenue Calculation). Data is modeled into a Star Schema and loaded into the PostgreSQL Data Warehouse.

Infrastructure

Containerization: The entire platform runs on Docker, ensuring portability and reproducibility across environments.

Orchestration: Apache Airflow manages the dependency graph, ensuring tasks run in the correct order and handling retries automatically.

Storage: Local file system mounted to Docker containers (simulating Cloud Storage like S3/GCS).

Compute: Python (Pandas) for data processing.

🛠 Tech Stack & Tools

Component

Technology

Justification

Language

Python 3.9+

Industry standard for Data Engineering and scripting.

Orchestration

Apache Airflow

Provides robust scheduling, dependency management, and monitoring.

Data Processing

Pandas

Efficiently handles the 100k+ record dataset for cleaning and transformation.

Data Warehouse

PostgreSQL

robust, SQL-compliant database acting as the serving layer for analytics.

Infrastructure

Docker & Docker Compose

Eliminates "it works on my machine" issues by standardizing the environment.

File Format

Parquet

Columnar storage format used in the Silver layer for compression and schema preservation.

📊 Data Model (Star Schema)

To optimize for analytical queries, the Gold layer is structured as a Star Schema:

Fact Table: fact_daily_usage (Contains metrics: data_used_mb, voice_minutes, revenue_cost)

Dimension Tables:

dim_customers (Customer demographics)

dim_plans (Product details and pricing)

dim_subscriptions (Contract start/end dates and status)

dim_date (Time dimension for temporal analysis)

🚀 Pipeline Workflow

The pipeline is orchestrated via three Airflow DAGs:

01_init_data_warehouse:

Goal: Initialize the PostgreSQL database.

Action: Creates the gold schema and all required tables (Facts & Dimensions) with proper constraints.

Features: Idempotent SQL script that safely handles existing constraints.

02_bronze_to_silver_etl:

Goal: Ingest and Clean.

Action: Reads raw CSVs from data/bronze, enforces data types (e.g., converting strings to datetime), handles nulls, and saves as optimized Parquet files in data/silver.

03_silver_to_gold_etl:

Goal: Transform and Load.

Action: Reads Silver Parquet files, performs joins to enrich usage data with Customer and Plan IDs, calculates Daily Revenue (Monthly Price / 30), and loads the final data into PostgreSQL.

📈 Key Business Transformations

Instead of raw data replication, we applied specific business logic:

Revenue Calculation: Pre-calculated revenue_cost in the ETL layer to ensure fast dashboard performance (Read-Heavy optimization).

Churn Indicators: Modeled subscription status ('Active'/'Inactive') based on end dates relative to the current date.

Data Integrity: Enforced Referential Integrity (Foreign Keys) in the Data Warehouse to ensure no "ghost" usage logs exist without valid customers or plans.

💻 How to Run Locally

Prerequisites

Docker Desktop installed and running.

Python 3.x installed.

Steps

Clone the Repository:

git clone [https://github.com/kunlay1/TelcoSphere_DE.git](https://github.com/kunlay1/TelcoSphere_DE.git)
cd TelcoSphere_DE


Generate Data:

pip install -r requirements.txt
python scripts/data_generator.py


This will create the data/bronze folder populated with 100k+ synthetic records.

Start Infrastructure:

docker-compose up -d


Wait for the Airflow Webserver and Postgres containers to become healthy.

Run Pipelines:

Access Airflow at http://localhost:8080 (User/Pass: admin/admin).

Trigger the DAGs in order:

01_init_data_warehouse

02_bronze_to_silver_etl

03_silver_to_gold_etl

Verify Data:

Access the Postgres database (Host: localhost, Port: 5433, User/Pass: airflow).

Query the gold.fact_daily_usage table.

🔮 Future Improvements

Cloud Migration: Move storage to AWS S3 and the Warehouse to Redshift.

Data Quality Checks: Implement Great Expectations for automated testing of data quality (e.g., no negative prices).

Scaling: Migrate the processing layer from Pandas to PySpark to handle Terabyte scale datasets.


AUTHOR: Kunle ROLE: Data Engineer

```mermaid
graph LR
    subgraph Docker_Environment [Docker Container]
        direction LR
        style Docker_Environment fill:#f9f9f9,stroke:#333,stroke-width:2px
        
        Source[Source<br/>Python Script] -->|Ingest| Bronze[(Bronze Layer<br/>CSV)]
        Bronze -->|Clean & Type| Silver[(Silver Layer<br/>Parquet)]
        Silver -->|Business Logic| Gold[(Gold Layer<br/>Postgres)]
    end

    Airflow{{Apache Airflow<br/>Orchestrator}} -.->|Trigger| Source
    Airflow -.->|Trigger| Bronze
    Airflow -.->|Trigger| Silver
    Airflow -.->|Trigger| Gold

    Gold --> Analytics[Analytics<br/>SQL/Dashboards]

    style Airflow fill:#e1f5fe,stroke:#01579b
    style Gold fill:#fff9c4,stroke:#fbc02d
    style Silver fill:#e0e0e0,stroke:#616161
    style Bronze fill:#d7ccc8,stroke:#5d4037
