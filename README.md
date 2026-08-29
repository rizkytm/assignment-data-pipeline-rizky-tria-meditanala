# Data Pipeline Assignment — Rizky Tria Meditanala

Pipeline pengolahan data otomotif dari dataset mentah hingga menjadi processed dataset yang siap dipakai untuk analisis atau pemodelan, mengikuti konsep ETL (Extract, Transform, Load).

## Deskripsi Dataset

Dataset berisi data spesifikasi mobil: atribut fisik (dimensi, berat), spesifikasi mesin (tipe, silinder, horsepower), konsumsi bahan bakar (city/highway mpg), dan harga. Dataset mentah terdiri dari **205 baris × 30 kolom**, termasuk kolom `transaction_date` yang mencatat waktu pencatatan data.

## Sumber Dataset

Dataset disediakan oleh program AI Engineering Bootcamp melalui [https://s.id/dataset-sesi-3](https://s.id/dataset-sesi-3) (`Dataset_Sesi_3.zip`), yang berisi:

- `automobileEDA_dirty_training.csv` — dataset utama yang diproses pipeline ini
- `automobileEDA.csv` — dataset original sebagai referensi
- `automobile_processed.csv` — clean dataset sebagai pembanding hasil

## Struktur Folder

```
data-pipeline-assignment/
├── data/
│   ├── raw/
│   │   └── automobileEDA_dirty_training.csv
│   └── processed/
│       └── automobileEDA_processed.csv
├── src/
│   └── pipeline.py
├── documentation/
│   └── data-flow-diagram.png
├── README.md
└── requirements.txt
```

## Kondisi Awal Dataset

Hasil inspeksi awal oleh `inspect_data()`:

- Ukuran: **205 baris × 30 kolom**
- Missing values: **17 sel** tersebar di 7 kolom

| Kolom | Jumlah Missing |
| :---- | -------------: |
| stroke | 4 |
| horsepower | 3 |
| price | 3 |
| transaction_date | 2 |
| make | 2 |
| num-of-doors | 2 |
| horsepower-binned | 1 |

- Duplikat: **4 baris** identik
- `transaction_date` terbaca sebagai teks dengan format campur (`2025-01-01`, `02/01/2025`, `01-03-2025`, `04-Jan-2025`)

## Permasalahan yang Ditemukan

1. Missing values pada 7 kolom (numerik dan kategorikal)
2. 4 baris duplikat
3. Penulisan kategori tidak konsisten — kapitalisasi: `ALFA-ROMERO`, `Audi`, `BMW`, `SEDAN`, `Sedan`, `AWD`, `RWD`, `MPFI`, `Mpfi`; spasi berlebih: `dodge␣␣`, `mercury␣␣`, `porsche␣␣`
4. Format tanggal tidak seragam pada `transaction_date`
5. Kolom kategorikal masih berbentuk teks dan kolom numerik belum memiliki skala seragam

## Data Cleaning

| Masalah | Metode | Alasan |
| :------ | :----- | :----- |
| 4 baris duplikat | `drop_duplicates()` | Baris identik tidak menambah informasi dan dapat membuat model bias |
| Kapitalisasi & spasi tidak konsisten | `str.strip().str.lower()` pada semua kolom teks | Menyeragamkan kategori agar tidak terhitung sebagai nilai berbeda (`MPFI` = `mpfi`) |
| Missing numerik (`stroke`, `horsepower`, `price`) | Diisi **median** kolom | Median tahan terhadap outlier dibanding mean, sehingga nilai isian lebih representatif |
| Missing kategorikal (`make`, `num-of-doors`, `horsepower-binned`) | Diisi **modus** kolom | Data kategorikal tidak bisa dirata-rata; nilai paling umum adalah asumsi paling aman |
| `transaction_date` | Kolom di-**drop** | Bukan atribut kendaraan, formatnya campur aduk, dan tidak dipakai pada dataset referensi bersih |

Missing values diisi, bukan dihapus barisnya, agar jumlah data tetap 201 baris sesuai dataset referensi bersih.

## Data Transformation

| Kolom | Metode | Alasan |
| :---- | :----- | :----- |
| `make` → `make_freq` | Frequency encoding | 22 kategori terlalu banyak untuk one-hot (menambah 22 kolom); proporsi kemunculan merangkumnya jadi satu angka |
| `horsepower-binned` → `horsepower_ordinal` | Ordinal encoding (Low=0, Medium=1, High=2) | Kategorinya berurutan, angka mempertahankan makna urutan |
| `num-of-doors` | Ordinal encoding (two=0, four=1) | Hanya 2 kategori dengan ukuran yang bisa diurutkan |
| `num-of-cylinders` | Mapping kata → angka (four=4, six=6, ...) | Jumlah silinder pada dasarnya numerik yang ditulis sebagai teks |
| `aspiration`, `body-style`, `drive-wheels`, `engine-location`, `engine-type`, `fuel-system` | One-hot encoding | Kategori tidak berurutan; kolom 0/1 terpisah mencegah model salah mengartikan urutan |
| `symboling`, `num-of-cylinders`, `curb-weight`, `engine-size`, `horsepower`, `peak-rpm`, `city-mpg`, `highway-mpg`, `price` | Min-Max Scaling `(x - min) / (max - min)` | Menyeragamkan skala ke rentang 0–1 agar kolom bernilai besar (misal `price` yang ribuan) tidak mendominasi analisis |

Contoh nilai sebelum dan sesudah transformasi:

| Kolom | Sebelum | Sesudah |
| :---- | :------ | :------ |
| `price` | 13495.0 | 0.2079 |
| `num-of-cylinders` | four | 0.2 (four → 4, lalu di-scale) |
| `make` | alfa-romero | 0.0149 (`make_freq`) |
| `horsepower-binned` | medium | 1 (`horsepower_ordinal`) |
| `num-of-doors` | two | 0 |
| `aspiration` | std | `aspiration_std` = 1, `aspiration_turbo` = 0 |

## Hasil Akhir

| Metrik | Sebelum | Sesudah |
| :----- | ------: | ------: |
| Jumlah baris | 205 | 201 |
| Jumlah kolom | 30 | 50 |
| Total missing values | 17 | 0 |
| Baris duplikat | 4 | 0 |

## Cara Menjalankan

```bash
# 1. Buat dan aktifkan virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Instal dependency
pip install -r requirements.txt

# 3. Jalankan pipeline dari root project
python3 src/pipeline.py
```

## Alur ETL

| Tahap | Function | Proses |
| :---- | :------- | :----- |
| **Extract** | `load_data()` | Membaca CSV mentah dari `data/raw/` |
| **Transform** | `inspect_data()` → `clean_data()` → `transform_data()` | Inspeksi kondisi awal, cleaning, encoding, dan scaling |
| **Load** | `save_data()` | Menyimpan hasil ke `data/processed/` |

```mermaid
flowchart LR
    A["Raw Dataset<br>automobileEDA_dirty_training.csv"]
    B["Load Data<br>load_data()"]
    C["Data Inspection<br>inspect_data()"]
    D["Data Cleaning<br>clean_data()"]
    E["Data Transformation<br>transform_data()"]
    F["Processed Dataset<br>automobileEDA_processed.csv"]

    A --> B --> C --> D --> E --> F
```

Dataset mentah hanya dibaca dan tidak pernah diubah; processed dataset dihasilkan otomatis setiap `pipeline.py` dijalankan.

## Lokasi Output

Processed dataset tersimpan di `data/processed/automobileEDA_processed.csv` (**201 baris × 50 kolom**).
