FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    libkrb5-dev \
    krb5-multidev \
    python3-dev \
    build-essential \
    libproj-dev \
    proj-data \
    proj-bin \
    libgeos-dev \
    curl \
    postgresql-client \
    iputils-ping \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Instalando o pip3, caso não esteja presente
# RUN apt-get install -y python3-pip
RUN pip install psycopg2-binary
RUN pip install configparser
RUN pip install arcgis==2.3.1
# RUN pip install socket
WORKDIR /app

COPY . .

EXPOSE 8000

CMD ["python3", "example/main.py"]