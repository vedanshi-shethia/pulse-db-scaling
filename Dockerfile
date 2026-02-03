FROM python:3.11-slim

# Install system dependencies if needed for psycogp2
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
RUN pip install --no-cache-dir \
    pandas \
    sqlalchemy \
    pymysql \
    psycopg2-binary \
    cryptography 

COPY . .

CMD ["python", "migrate.py"]