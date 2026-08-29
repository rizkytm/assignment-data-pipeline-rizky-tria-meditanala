from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw" / "automobileEDA_dirty_training.csv"
PROCESSED_DATA_DIR = BASE_DIR / "data" / \
    "processed" / "automobileEDA_processed.csv"


def load_data(path):
    """Extract: membaca dataset mentah dari CSV."""
    return pd.read_csv(path)


def inspect_data(df):
    """Memeriksa kondisi awal dataset."""
    print("=== 5 BARIS PERTAMA ===")
    print(df.head())

    print("\n=== UKURAN DATASET (baris, kolom) ===")
    print(df.shape)

    print("\n=== TIPE DATA TIAP KOLOM ===")
    print(df.dtypes)

    print("\n=== MISSING VALUES PER KOLOM ===")
    print(df.isna().sum())

    print("\n=== JUMLAH BARIS DUPLIKAT ===")
    print(df.duplicated().sum())

    print("\n=== NILAI UNIK KOLOM KATEGORIKAL ===")
    categorical_cols = df.select_dtypes(include="str").columns
    for col in categorical_cols:
        print(f"\n--- {col} ---")
        print(df[col].value_counts(dropna=False))


def clean_data(df):
    """Membersihkan dataset: duplikat, format teks, missing values."""
    print("\n=== SEBELUM CLEANING ===")
    print(f"Jumlah baris: {len(df)}")
    print(f"Total missing values: {df.isna().sum().sum()}")
    print(f"Baris duplikat: {df.duplicated().sum()}")

    df = df.drop_duplicates()

    str_cols = df.select_dtypes(include="str").columns
    for col in str_cols:
        df[col] = df[col].str.strip().str.lower()

    numeric_na = ["stroke", "horsepower", "price"]
    for col in numeric_na:
        df[col] = df[col].fillna(df[col].median())

    categorical_na = ["make", "num-of-doors", "horsepower-binned"]
    for col in categorical_na:
        df[col] = df[col].fillna(df[col].mode()[0])

    df = df.drop(columns=["transaction_date"])

    print("\n=== SESUDAH CLEANING ===")
    print(f"Jumlah baris: {len(df)}")
    print(f"Total missing values: {df.isna().sum().sum()}")
    print(f"Baris duplikat: {df.duplicated().sum()}")

    return df


def transform_data(df):
    """Transformasi: encoding kategorikal dan min-max scaling numerik."""
    print("\n=== TRANSFORMASI ===")

    print("\n-- Frequency Encoding: make --")
    df["make_freq"] = df["make"].map(df["make"].value_counts(normalize=True))
    print(df[["make", "make_freq"]].head(3))
    df = df.drop(columns=["make"])

    print("\n-- Ordinal Encoding: horsepower-binned --")
    hp_map = {"low": 0, "medium": 1, "high": 2}
    df["horsepower_ordinal"] = df["horsepower-binned"].map(hp_map)
    print(df[["horsepower-binned", "horsepower_ordinal"]].head(3))
    df = df.drop(columns=["horsepower-binned"])

    print("\n-- Ordinal Encoding: num-of-doors & num-of-cylinders --")
    df["num-of-doors"] = df["num-of-doors"].map({"two": 0, "four": 1})
    df["num-of-cylinders"] = df["num-of-cylinders"].map({
        "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "twelve": 12
    })
    print("num-of-doors:", df["num-of-doors"].head(3).tolist())
    print("num-of-cylinders:", df["num-of-cylinders"].head(3).tolist())

    print("\n-- One-Hot Encoding: 6 kolom kategorikal --")
    df = pd.get_dummies(df, columns=[
        "aspiration", "body-style", "drive-wheels", "engine-location", "engine-type", "fuel-system"
    ], dtype=int)
    print(f"Jumlah kolom setelah one-hot encoding: {df.shape[1]}")

    print("\n-- Min-Max Scaling: 9 kolom numerik --")
    scale_cols = ["symboling", "num-of-cylinders", "curb-weight", "engine-size",
                  "horsepower", "peak-rpm", "city-mpg", "highway-mpg", "price"]
    print("price sebelum:", df["price"].head(3).tolist())
    for col in scale_cols:
        df[col] = (df[col] - df[col].min()) / (df[col].max() - df[col].min())
    print("price sesudah:", df["price"].head(3).tolist())

    return df


def save_data(df, path):
    """Save: menyimpan dataset hasil pemrosesan ke CSV baru."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"\nProcessed dataset tersimpan di: {path}")
    print(f"Ukuran akhir: {df.shape[0]} baris x {df.shape[1]} kolom")

if __name__ == "__main__":
    df = load_data(RAW_DATA_DIR)
    inspect_data(df)
    df = clean_data(df)
    df = transform_data(df)
    save_data(df, PROCESSED_DATA_DIR)
