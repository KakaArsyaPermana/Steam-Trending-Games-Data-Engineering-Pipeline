**Steam Trending Games Data Engineering Pipeline**

# Overview

Proyek ini membangun arsitektur end-to-end Data Engineering pipeline untuk memantau ekosistem game di platform Steam secara near real-time. Sistem ini menggabungkan data dinamis dari dua sumber utama guna menghasilkan wawasan mendalam terkait perilaku pemain dan tren pasar.

Pipeline ini dirancang untuk menyediakan data terstruktur di Data Warehouse yang siap digunakan dalam analisis, khususnya untuk mengeksplorasi korelasi antara jumlah pemain aktif dengan metrik pendukung seperti harga, genre, dan developer.

Selain itu, sistem memastikan seluruh proses-mulai dari ekstraksi, transformasi, hingga penyimpanan data-berjalan secara otomatis, terstruktur, dan terjadwal. Dengan demikian, data yang tersedia selalu dalam kondisi bersih, konsisten, dan siap digunakan untuk kebutuhan analisis.

# WORKFLOW

## Extraction Workflow (Data Ingestion)
![alt text](docs/images/image.png)
Tahap awal dari pipeline ini adalah proses **Ingestion**, di mana data mentah ditarik dari dua sumber eksternal secara paralel untuk kemudian disimpan ke dalam **Raw Layer (Data Lake)**.

**1\. SteamDB Extraction (Web Automation)**

- **Metode:** Menggunakan **Web Automation Extracting**. Karena SteamDB tidak menyediakan API publik yang terbuka untuk data pemain real-time secara cuma-cuma, proses ini dilakukan dengan teknik otomatisasi web.
- **Data yang Diambil:** Fokus utama adalah mengambil APP_ID, NAME, dan status EXTRACT (jumlah pemain aktif saat ini).
- **Trigger:** Berjalan setiap jam untuk menangkap fluktuasi data yang sangat dinamis.

**2\. SteamSpy Extraction (API-Based)**

- **Metode:** Menggunakan **API Extract**. Proses ini melakukan request ke endpoint SteamSpy menggunakan APP_ID yang didapatkan dari daftar game yang sedang tren.
- **Data yang Diambil:** Mengambil metadata pendukung yang lebih statis namun detail, meliputi:
  - **Identitas:** NAME, PUBLISHER.
  - **Metrik Reputasi:** SCORE_RANK, POSITIVE, NEGATIVE, USER_SCORE.
  - **Metrik Engagement:** OWNERS, AVG_FOREVER, AVG_2WEEKS, MEDIAN_FOREVER, MEDIAN_2WEEKS.
  - **Finansial & Klasifikasi:** PRICE, INITIAL_PRICE, LANGUAGES, dan TAGS.

**3\. Loading to Raw Layer**

- **Penyimpanan:** Kedua aliran data (SteamDB & SteamSpy) dikirim melalui perintah **LOAD** ke dalam satu pusat penyimpanan tunggal.
- **Target:** **Data Lake (Raw Layer)**. Data disimpan dalam format aslinya tanpa modifikasi besar untuk menjaga integritas data sumber sebelum masuk ke tahap _Transformation_.

## Transformation Workflow (Data Processing)
![alt text](docs/images/image-1.png)
Setelah data terkumpul di Raw Layer, sistem menjalankan proses transformasi paralel untuk mengubah data mentah menjadi informasi yang terstruktur dan siap guna di **Clean Layer (Data Lake)**.

**1\. SteamDB Transformation (Fact Table Processing)**

Alur ini bertujuan untuk membangun tabel fakta aktivitas pemain (FACT_PLAYER_ACTIVITY):

- **Standardization:** Menyeragamkan nama kolom agar konsisten.
- **Cleaning Concurrent Players:** Membersihkan karakter non-numerik pada data jumlah pemain aktif.
- **Type Casting & Date Conversion:** Mengubah tipe data ke numerik dan mengonversi format waktu agar sesuai dengan standar database.
- **Data Integrity:** Menghapus duplikasi data (**Handling Duplicates**) dan menangani nilai kosong (**Handling Null Values**).
- **Output:** Data disimpan dalam format **Parquet** yang teroptimasi untuk performa kueri tinggi.

**2\. SteamSpy Transformation (Dimension Table Processing)**

Alur ini membangun tabel dimensi game (DIM_GAMES) sebagai data penunjang:

- **String Manipulation:** Melakukan penggantian nilai string kosong atau tidak valid menjadi **NaN (Not a Number)** untuk konsistensi analitik.
- **Column Transformation:** Standarisasi atribut seperti Developer, Publisher, dan Price.
- **Type Casting:** Memastikan harga dan skor memiliki tipe data _float_ atau _integer_.
- **Refining Data:** Proses penghapusan data ganda dan penanganan nilai null untuk memastikan metadata game akurat.
- **Output:** Sama seperti SteamDB, hasil akhir disimpan dalam format **Parquet**.

**Target Storage: Clean Layer**

Hasil akhir dari kedua proses transformasi ini adalah dua tabel utama yang disimpan di **Clean Layer Data Lake**:

| **Tabel**                | **Jenis** | **Key Metrics/Atributes**                                             |
| ------------------------ | --------- | --------------------------------------------------------------------- |
| **FACT_PLAYER_ACTIVITY** | Fact      | APP_ID, GAME_NAME, CONCURRENT_PLAYERS                                 |
| **DIM_GAMES**            | Dimension | APP_ID, GAME_NAME, DEVELOPER_NAME, PUBLISHER_NAME, PRICE, GENRE, dll. |

## Load Workflow (Data Warehouse Ingestion)

**Tahap Load adalah proses final dalam pipeline di mana data yang telah divalidasi dan dibersihkan di _Clean Layer_ dipindahkan ke ClickHouse Data Warehouse. Proses ini dirancang untuk menjamin integritas data melalui mekanisme otomatisasi infrastruktur dan logika pencegahan duplikasi.**

**1\. SteamDB Load (Fact Table: fact_player_activity)**
![alt text](docs/images/image-2.png)
**Proses ini menangani data transaksi/pemain aktif yang bersifat _time-series_ (berubah setiap jam).**

- **Data Retrieval (From MinIO Clean Layer):**
  - **Bucket Validation: Pipeline melakukan pengecekan ketersediaan bucket CLEAN di MinIO.**
  - **Stream Processing: File fact_players (Parquet) ditarik dan dibaca ke dalam DataFrame secara efisien.**
  - **Metadata Extraction: Sistem mengambil informasi extracted*at dari baris pertama sebagai penanda waktu (\_snapshot*) untuk validasi.**
- **Infrastructure Automated Validation:**
  - **Self-Healing Database: Jika database ClickHouse belum tersedia, sistem akan membuatnya secara otomatis.**
  - **Schema Management: Sistem mengecek keberadaan tabel fact_player_activity. Jika absen, sistem mengeksekusi script DDL untuk membuat tabel dengan struktur yang sesuai.**
- **Incremental Load Logic (Timestamp Matching):**
  - **Max Timestamp Check: Kueri ke ClickHouse untuk mengambil nilai max(extracted_at) terbaru.**
  - **Collision Prevention: Jika extracted*at dari Data Lake sama dengan di Warehouse, proses akan dihentikan (\_skip*). Jika berbeda, data dianggap sebagai _snapshot_ jam terbaru.**
- **Data Warehouse Loading:**
  - **Bulk Insert: Menggunakan fungsi insert_df untuk memasukkan seluruh record pemain aktif secara masif.**
  - **Audit Logging: Pencatatan jumlah data yang masuk dan penanganan kegagalan untuk kebutuhan _debugging_ di Airflow.**

**2\. SteamSpy Load (Dimension Table: dim_games)**
![alt text](docs/images/image-3.png)
**Proses ini menangani data master game yang bersifat pelengkap dan statis.**

- **Data Retrieval (From MinIO Clean Layer):**
  - **Koneksi S3: Membangun koneksi ke MinIO menggunakan utilitas S3.**
  - **Validasi & Read: Memastikan bucket tersedia, lalu membaca data dim_games (Parquet) langsung ke memori melalui BytesIO untuk kecepatan maksimal.**
- **Data Warehouse Validation (ClickHouse):**
  - **Database & Table Check: Verifikasi otomatis keberadaan database dan tabel dim*games. Jika belum ada, sistem menjalankan perintah CREATE DATABASE dan membaca file SQL \_schema* untuk melakukan CREATE TABLE.**
- **Upsert Logic (Handling Duplicates):**
  - **Comparison: Sistem menarik daftar seluruh app_id yang sudah terdaftar di Data Warehouse.**
  - **Filtering: Melakukan filter pada DataFrame sehingga hanya app_id baru (yang belum ada di ClickHouse) yang akan diproses.**
  - **Logging: Memberikan informasi jumlah data baru yang ditemukan atau status jika tidak ada pembaruan.**
- **Final Ingestion:**
  - **Insert: Data yang telah difilter (hanya data unik baru) dimasukkan ke ClickHouse menggunakan metode insert_df.**
  - **Audit Trail: Setiap tahapan dari koneksi hingga status akhir dicatat dalam log sistem untuk monitoring rutin.**

# Orkestrasi & Penjadwalan

Seluruh pipeline data ini dikelola dan diatur menggunakan **Apache Airflow**. Penggunaan orkestrator ini memastikan bahwa setiap tahap dalam siklus hidup data berjalan secara otomatis, terstruktur, dan terkontrol.

- **Automated Scheduling:** Pipeline dijadwalkan berjalan setiap jam untuk menangkap fluktuasi data pemain secara _real-time_.
- **Dependency Management:** Memastikan tahap _Transform_ hanya berjalan setelah _Extraction_ sukses, dan _Load_ hanya berjalan setelah _Transform_ selesai.
- **Error Handling & Retries:** Airflow secara otomatis melakukan percobaan ulang (_retry_) jika terjadi kegagalan koneksi pada API atau proses _scraping_.
- **Centralized Monitoring:** Memantau kesehatan seluruh aliran data melalui dashboard Airflow yang intuitif.

# Tools dan Teknologi

Proyek ini dibangun menggunakan kombinasi teknologi modern untuk menjamin performa tinggi dan skalabilitas sistem.

| **Kategori**             | **Teknologi**                                    |
| ------------------------ | ------------------------------------------------ |
| **Programming Language** | **Python 3.x**                                   |
| **Version Control**      | **Git** & **GitHub** (Remote Repository)         |
| **Containerization**     | **Docker** (Isolation & Deployment)              |
| **Orchestration**        | **Apache Airflow** (Workflow Management)         |
| **Data Lake**            | **MinIO** (Object Storage - S3 Compatible)       |
| **Data Warehouse**       | **ClickHouse** (Columnar Database for Analytics) |
| **Extraction Tools**     | **Selenium** (Web Automation) & **REST API**     |
| **Data Processing**      | **Pandas**                                       |

## Python Libraries

Dependensi utama yang digunakan dalam pengembangan pipeline:

- **Data Ingestion:** requests (API), selenium (Scraping), boto3 (MinIO/S3 Connection).
- **Data Processing:** pandas, io, json.
- **Database Ingestion:** clickhouse-connect (High-speed Warehouse Ingestion).
- **Utilities:** pytz (Timezone management), datetime.

### Infrastructure Setup

Seluruh layanan (Airflow, MinIO, ClickHouse) dijalankan di dalam **Docker Containers** menggunakan docker-compose. Hal ini memudahkan replikasi _environment_ pengembangan ke dalam _production_ tanpa kendala perbedaan sistem operasi.

# Prerequisites

Sebelum menjalankan proyek ini, pastikan perangkat Anda telah terinstal beberapa perangkat lunak berikut:

- [**Git**](https://www.google.com/search?q=https://git-scm.com/downloads)**:** Untuk mengelola _version control_ dan melakukan _clone_ repository.
- [**Docker & Docker Compose**](https://www.docker.com/products/docker-desktop/)**:** Diperlukan untuk menjalankan seluruh infrastruktur (Airflow, MinIO, ClickHouse) di dalam _container_.
- [**Visual Studio Code (VS Code)**](https://code.visualstudio.com/)**:** Editor teks yang direkomendasikan untuk meninjau kode dan konfigurasi.

Berikut adalah versi yang telah dirapikan dan diformat ulang agar siap disalin ke dalam file README.md Anda. Saya telah menyempurnakan struktur tabel, blok kode, dan instruksi langkah demi langkahnya.

# How to Run

Ikuti panduan di bawah ini untuk menginstal dan menjalankan seluruh infrastruktur pipeline data di mesin lokal Anda.

**1️⃣ Clone Repository**

Pertama, salin repository ini ke direktori lokal Anda:

Bash

git clone <https://github.com/username/data-engineering-project.git>

cd data-engineering-project

**2️⃣ Konfigurasi Environment**

Buat file bernama .env pada direktori _root_ proyek. File ini digunakan untuk menyimpan kredensial akses layanan Airflow, MinIO, dan ClickHouse secara aman.

Buat file di dalam docker dengan nama .env

**Contoh isi file .env:**

Cuplikan kode

\# Airflow configuration  
\_AIRFLOW*WWW_USER_USERNAME=  
\_AIRFLOW_WWW_USER_PASSWORD=  
AIRFLOW_UID=50000  
AIRFLOW_PROJ_DIR=../airflow  
AIRFLOW*\_CORE\_\_LOAD_EXAMPLES=  
PYTHONPATH=/opt/airflow  
<br/>\# ClickHouse configuration  
CLICKHOUSE_DB=  
CLICKHOUSE_USER=  
CLICKHOUSE_PASSWORD=  
<br/>\# MinIO configuration  
MINIO_ROOT_USER=  
MINIO_ROOT_PASSWORD=  
MINIO_SERVER_URL=<http://localhost:9000**Catatan>:\*\* Sesuaikan nilai variabel di atas dengan kebutuhan keamanan Anda.

**3️⃣ Menjalankan Infrastruktur dengan Docker**

Proyek ini menggunakan **Docker Compose** untuk mengorkestrasi seluruh layanan. Jalankan perintah berikut untuk membangun dan menyalakan semua _container_:

Bash

docker compose up -d --build

Perintah ini akan mengaktifkan layanan berikut secara otomatis:

- **Apache Airflow:** Webserver, Scheduler, Worker, dan Postgres Metadata.
- **MinIO:** Bertindak sebagai **Data Lake** (Object Storage).
- **ClickHouse:** Bertindak sebagai **Data Warehouse** (Analytic Database).

**4️⃣ Akses Dashboard Layanan**

Setelah status seluruh _container_ menjadi healthy, Anda dapat mengakses antarmuka masing-masing layanan melalui _browser_:

| **Service**         | **URL**                                                                        | **Default Credentials**   |
| ------------------- | ------------------------------------------------------------------------------ | ------------------------- |
| **Airflow UI**      | [http://localhost:8080](https://www.google.com/search?q=http://localhost:8080) | Sesuai .env (admin/admin) |
| **MinIO Console**   | [http://localhost:9001](https://www.google.com/search?q=http://localhost:9001) | Sesuai .env               |
| **ClickHouse HTTP** | [http://localhost:8123](https://www.google.com/search?q=http://localhost:8123) | Sesuai .env               |

**5️⃣ Menjalankan Pipeline (DAG)**

Untuk mengeksekusi aliran data secara otomatis:

- Buka **Airflow UI**.
- Cari DAG dengan nama: steam_data_pipeline_hourly.
- Aktifkan DAG dengan menekan tombol **Unpause** (saklar di sebelah kiri nama DAG).
- Klik tombol **Trigger DAG** (ikon _play_) untuk menjalankan pipeline secara manual pertama kali.
- Pantau progres setiap _task_ (Extract, Transform, Load) melalui **Graph View** atau **Grid View** di Airflow Logs.