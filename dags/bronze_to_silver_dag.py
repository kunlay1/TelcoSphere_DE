from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.dates import days_ago

default_args = {
    'owner': 'airflow',
    'start_date': days_ago(1),
}

with DAG(
    '02_bronze_to_silver_etl',
    default_args=default_args,
    description='Processing Raw CSVs into Cleaned Parquet',
    schedule_interval='@daily',
    catchup=False,
    tags=['telcosphere', 'etl']
) as dag:

    # Task 1: Install Dependencies
    # In a production environment, these would be pre-installed in the Docker image.
    # For this project, we install them at runtime.
    install_deps = BashOperator(
        task_id='install_dependencies',
        bash_command='pip install pyarrow fastparquet'
    )

    # Task 2: Run the ETL Script
    # This executes the script we just wrote, located in the mapped /scripts volume.
    run_etl = BashOperator(
        task_id='run_cleaning_script',
        bash_command='python /opt/airflow/scripts/etl_bronze_to_silver.py'
    )

    install_deps >> run_etl