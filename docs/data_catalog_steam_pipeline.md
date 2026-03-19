Steam Data Engineering Project - Data Catalog

# 1\. Raw Layer

Raw layer menyimpan data mentah dari API tanpa transformasi signifikan. Data disimpan dalam format JSON di data lake.

## 1.1 steamdb_data_games

Sumber: SteamDB

Deskripsi: Data jumlah pemain aktif (concurrent players) untuk game yang populer di Steam.

Contoh Data:

{  
"player": "1,253,919",  
"name": "Counter-Strike 2",  
"app_id": "730",  
"extracted_at": "2026-03-07 05:00:00"  
}

| Column       | Type     | Description                                     |
| ------------ | -------- | ----------------------------------------------- |
| player       | string   | Jumlah pemain aktif (format string dengan koma) |
| name         | string   | Nama game                                       |
| app_id       | string   | ID unik game di Steam                           |
| extracted_at | datetime | Waktu data diambil dari API                     |

## 1.2 steamdb_appid

Sumber: SteamDB

Deskripsi: Daftar app_id game yang akan digunakan untuk mengambil data tambahan dari SteamSpy API.

Contoh Data:

{"app_id": "730"}  
{"app_id": "570"}

| Column | Type   | Description           |
| ------ | ------ | --------------------- |
| app_id | string | ID unik game di Steam |

## 1.3 steamspy_dimensional

Sumber: SteamSpy API

Deskripsi: Metadata lengkap game termasuk developer, publisher, genre, dan statistik pemain.

Contoh Data:

{  
"appid": 570,  
"name": "Dota 2",  
"developer": "Valve",  
"publisher": "Valve",  
"positive": 2037143,  
"negative": 461826,  
"owners": "100,000,000 .. 200,000,000",  
"ccu": 623941,  
"genre": "Action, Strategy, Free To Play"  
}

| Column          | Type    | Description                      |
| --------------- | ------- | -------------------------------- |
| appid           | integer | ID game                          |
| name            | string  | Nama game                        |
| developer       | string  | Developer game                   |
| publisher       | string  | Publisher game                   |
| positive        | integer | Jumlah review positif            |
| negative        | integer | Jumlah review negatif            |
| owners          | string  | Estimasi jumlah pemilik game     |
| average_forever | integer | Rata-rata waktu bermain          |
| average_2weeks  | integer | Rata-rata waktu bermain 2 minggu |
| price           | string  | Harga game                       |
| discount        | string  | Diskon game                      |
| ccu             | integer | Concurrent players               |
| languages       | string  | Bahasa yang didukung             |
| genre           | string  | Genre game                       |
| tags            | json    | Tag game                         |

# 2\. Clean / Warehouse Layer

Data pada layer ini sudah melalui proses cleaning dan transformasi sehingga siap digunakan untuk analitik.

## 2.1 dim_games

Tipe: Dimension Table

Deskripsi: Menyimpan metadata game yang digunakan untuk analisis.

Contoh Data:

{  
"app_id": "570",  
"developer_name": "Valve",  
"publisher_name": "Valve",  
"initial_price": 0,  
"genre": "Action, Strategy, Free To Play",  
"languages": "English, Russian, Chinese"  
}

| **Column**     | **Type** | **Description**      |
| -------------- | -------- | -------------------- |
| app_id         | string   | ID unik game         |
| developer_name | string   | Nama developer game  |
| publisher_name | string   | Nama publisher game  |
| initial_price  | integer  | Harga awal game      |
| genre          | string   | Genre game           |
| languages      | string   | Bahasa yang tersedia |

## 2.2 fact_player_activity

Tipe: Fact Table

Deskripsi: Menyimpan data aktivitas pemain yang diperoleh dari SteamDB pada waktu tertentu..

Contoh Data:

{  
"concurrent_players": 1253919,  
"game_name": "Counter-Strike 2",  
"app_id": "730",  
"extracted_at": "2026-03-07 05:00:00"  
}

| **Column**         | **Type** | **Description**                      |
| ------------------ | -------- | ------------------------------------ |
| app_id             | string   | ID game                              |
| game_name          | string   | Nama game                            |
| concurrent_players | integer  | Jumlah pemain aktif secara bersamaan |
| extracted_at       | datetime | Waktu pengambilan data               |

# Data Model

Relasi antar tabel:  
<br/>dim_games  
|  
| app_id  
|  
fact_player_activity  
<br/>Penjelasan:  
\- dim_games menyimpan metadata game  
\- fact_player_activity menyimpan data aktivitas pemain  
\- Relasi menggunakan app_id

# Data Pipeline Overview

SteamDB API / SteamSpy API → Apache Airflow → MinIO (Raw Data Lake) → Python Transformation → ClickHouse Data Warehouse

**SteamDB API** - Sumber data yang menyediakan informasi jumlah pemain aktif pada suatu game (concurrent players).

**SteamSpy API** - Sumber data yang menyediakan metadata game seperti developer, publisher, genre, dan bahasa.

**Apache Airflow** - Digunakan untuk melakukan orkestrasi proses extraction data dari SteamDB dan SteamSpy secara terjadwal.

**MinIO Raw Layer** - Menyimpan data mentah hasil ekstraksi dari kedua API sebelum diproses lebih lanjut.

**Data Transformation (Python/Pandas)** - Membersihkan, menyesuaikan struktur data, dan mempersiapkan data untuk dimuat ke data warehouse.

**ClickHouse Data Warehouse** - Menyimpan data yang sudah terstruktur untuk kebutuhan analisis.

# Update Schedule

| **Dataset**                                             | **Frequency**                       |
| ------------------------------------------------------- | ----------------------------------- |
| steamdb_data_games (Raw) / fact_player_activity (Clean) | Hourly (at minute 15 of every hour) |
| steamspy_dimensional (Raw) / dim_games (Clean)          | Monthly                             |

# Storage Location

| Layer       | Storage    |
| ----------- | ---------- |
| Raw Layer   | MinIO      |
| Clean Layer | MinIO      |
| Warehouse   | ClickHouse |