# High-Frequency Trading (HFT) Analytics Warehouse & ML Pipeline

An end-to-end data engineering and deep learning system built to ingest, warehouse, and predict micro-price movements for crypto assets.

## 🏗️ Architecture: Medallion Design
I implemented a **Medallion Architecture** to ensure data integrity and scalability:
* **Bronze Layer:** Raw OHLCV data ingested via Binance API (`ccxt`).
* **Silver Layer:** Cleaned, standardized, and stored in a **Supabase (PostgreSQL)** cloud warehouse with optimized indexing.
* **Gold Layer:** Feature-engineered dataset utilized for training a **Long Short-Term Memory (LSTM)** neural network.

## 🚀 Key Features
* **Precision Handling:** Used `NUMERIC` types in SQL to prevent floating-point errors in financial data.
* **Idempotent ETL:** Developed an `upsert` logic for cloud synchronization to prevent data duplication.
* **Deep Learning:** Built a multi-layer LSTM model with **Dropout layers** to mitigate overfitting.

## 🛠️ Tech Stack
* **Database:** Supabase (PostgreSQL)
* **Language:** Python (Pandas, NumPy)
* **ML Framework:** TensorFlow / Keras
* **API:** Binance (CCXT)