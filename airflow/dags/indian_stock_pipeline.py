from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
import yfinance as yf
import psycopg2
import logging

default_args = {
    'owner': 'airflow',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

STOCKS = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'WIPRO.NS']

def fetch_and_load_stocks():
    conn = psycopg2.connect(
        host='postgres',
        database='stock_db',
        user='dbt_user',
        password='dbt_pass'
    )
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS raw.stock_prices (
            id SERIAL PRIMARY KEY,
            ticker VARCHAR(20),
            trade_date DATE,
            open_price NUMERIC(12,4),
            high_price NUMERIC(12,4),
            low_price NUMERIC(12,4),
            close_price NUMERIC(12,4),
            volume BIGINT,
            loaded_at TIMESTAMP DEFAULT NOW(),
            UNIQUE(ticker, trade_date)
        )
    ''')
    conn.commit()

    for ticker in STOCKS:
        logging.info(f'Fetching data for {ticker}')
        df = yf.download(ticker, period='6mo', interval='1d', auto_adjust=True)

        if df.empty:
            logging.warning(f'No data for {ticker}')
            continue

        df = df.reset_index()
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]

        for _, row in df.iterrows():
            cur.execute('''
                INSERT INTO raw.stock_prices
                    (ticker, trade_date, open_price, high_price, low_price, close_price, volume)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (ticker, trade_date) DO NOTHING
            ''', (
                ticker,
                row['Date'].date(),
                float(row['Open']),
                float(row['High']),
                float(row['Low']),
                float(row['Close']),
                int(row['Volume'])
            ))

        conn.commit()
        logging.info(f'Loaded {len(df)} rows for {ticker}')

    cur.close()
    conn.close()

with DAG(
    dag_id='indian_stock_pipeline',
    default_args=default_args,
    description='Fetch Indian stock data and transform with dbt',
    schedule_interval='0 18 * * 1-5',
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['stocks', 'india', 'yfinance', 'dbt'],
) as dag:

    fetch_stocks = PythonOperator(
        task_id='fetch_and_load_stocks',
        python_callable=fetch_and_load_stocks,
    )

    dbt_run = BashOperator(
        task_id='dbt_run',
        bash_command='cd /opt/airflow/dbt && dbt run --profiles-dir /opt/airflow/dbt',
    )

    dbt_test = BashOperator(
        task_id='dbt_test',
        bash_command='cd /opt/airflow/dbt && dbt test --profiles-dir /opt/airflow/dbt',
    )

    fetch_stocks >> dbt_run >> dbt_test
