FROM apache/airflow:2.9.1

USER root
RUN apt-get update && apt-get install -y libpq-dev gcc && apt-get clean

USER airflow
RUN pip install --no-cache-dir \
    yfinance \
    pandas \
    psycopg2-binary \
    dbt-core==1.8.0 \
    dbt-postgres==1.8.0
