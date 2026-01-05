from airflow import DAG
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago
from airflow import settings
from airflow.models import Connection

# --- Configuration ---
# 'postgres_default' is the connection ID we want to use.
DB_CONN_ID = 'postgres_default'

default_args = {
    'owner': 'airflow',
    'start_date': days_ago(1),
}

def create_or_update_connection():
    """
    Creates or updates the 'postgres_default' connection to ensure it points 
    correctly to the 'postgres' service with the right credentials.
    """
    conn_id = DB_CONN_ID
    session = settings.Session()
    
    # Check if connection exists
    existing_conn = session.query(Connection).filter(Connection.conn_id == conn_id).first()
    
    # Define the correct connection parameters based on docker-compose
    new_host = 'postgres'
    new_login = 'airflow'
    new_password = 'airflow'
    new_schema = 'airflow'
    new_port = 5432

    if existing_conn is None:
        print(f"Connection {conn_id} not found. Creating it...")
        new_conn = Connection(
            conn_id=conn_id,
            conn_type='postgres',
            host=new_host,
            login=new_login,
            password=new_password,
            schema=new_schema,
            port=new_port
        )
        session.add(new_conn)
    else:
        print(f"Connection {conn_id} exists. Updating credentials to ensure correctness...")
        existing_conn.host = new_host
        existing_conn.login = new_login
        existing_conn.password = new_password
        existing_conn.schema = new_schema
        existing_conn.port = new_port
        session.add(existing_conn) # Update the existing object

    session.commit()
    print(f"Connection {conn_id} configured successfully.")

# --- DAG Definition ---
with DAG(
    '01_init_data_warehouse',
    default_args=default_args,
    description='Initializes the Gold Schema and Tables in Postgres',
    schedule_interval='@once', 
    catchup=False,
    tags=['setup', 'telcosphere'],
    template_searchpath=['/opt/airflow/sql'] 
) as dag:

    # Task 1: Ensure DB Connection is Correct
    setup_connection = PythonOperator(
        task_id='setup_postgres_connection',
        python_callable=create_or_update_connection
    )

    # Task 2: Create Tables
    create_tables = PostgresOperator(
        task_id='create_star_schema',
        postgres_conn_id=DB_CONN_ID,
        sql='init_dw.sql' 
    )

    # Set dependency
    setup_connection >> create_tables