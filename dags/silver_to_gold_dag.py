from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.dates import days_ago

default_args = {
    'owner': 'airflow',
    'start_date': days_ago(1),
}

with DAG(
    '03_silver_to_gold_etl',
    default_args=default_args,
    description='Load Cleaned Data into Postgres Data Warehouse',
    schedule_interval='@daily',
    catchup=False,
    tags=['telcosphere', 'dw']
) as dag:

    # Task: Run the Loading Script
    # We need 'psycopg2-binary' and 'sqlalchemy' installed for pandas.to_sql
    install_deps = BashOperator(
        task_id='install_db_deps',
        bash_command='pip install psycopg2-binary sqlalchemy'
    )

    run_loading = BashOperator(
        task_id='run_loading_script',
        bash_command='python /opt/airflow/scripts/etl_silver_to_gold.py'
    )

    install_deps >> run_loading