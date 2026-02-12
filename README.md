# Steam Trending Games Data Engineering Pipeline

## Overview
Project ini bertujuan untuk membangun **end-to-end Data Engineering pipeline** yang memproses **data trending games pada Steam**.  
Pipeline ini mencakup proses **ETL (Extract, Transform, Load)** agar data siap dianalisis dan digunakan di **Data Warehouse**.

## Workflow

### Extract
- Mengambil **data transaksi** dari Steam menggunakan **web scraping dengan Selenium**.
- Mengambil **data dimensi** dari **Steam Spy API**.
- Hasil ekstraksi berupa file **JSON** yang disimpan sementara di **Data Lake**.

### Load ke Data Lake
- Data mentah disimpan di **MinIO** sebagai Data Lake, memudahkan penyimpanan dan akses sebelum transformasi.

### Transform
- Data dibersihkan, digabung, dan diproses menggunakan **Apache Spark**, sehingga siap dimuat ke **Data Warehouse**.

### Load ke Data Warehouse
- Data yang sudah tertransformasi dimuat ke **ClickHouse Data Warehouse** untuk analisis cepat dan reporting.

### Orkestrasi & Penjadwalan
- Seluruh pipeline dijadwalkan dan dikelola menggunakan **Apache Airflow**, sehingga proses ETL berjalan otomatis dan terkontrol.

## Tools dan Teknologi yang Digunakan
- **Version Control:** Git  dan github (server)
- **Containerization:** Docker  
- **Programming:** Python  
	- libray python : 
requests>=2.31.0
selenium>=4.11.2
pyspark>=3.5.0
pandas>=2.1.0
boto3>=1.26.0
clickhouse-connect>=0.7.15

- **Data Extraction:** Selenium  
- **Data Processing:** Apache Spark  
- **Data Lake:** MinIO  
- **Data Warehouse:** ClickHouse  
- **Pipeline Orchestration:** Apache Airflow  


Pipeline ini memungkinkan pengolahan data Steam secara **otomatis, terstruktur, dan dapat diakses** untuk analisis performa game, tren pengguna Steam

How to Run
1️⃣ Clone Repository
git clone https://github.com/username/data-engineering-project.git
cd data-engineering-project
