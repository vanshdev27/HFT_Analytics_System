import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from supabase import create_client
from dotenv import load_dotenv, find_dotenv
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

# 1. SETUP & DATA FETCHING
load_dotenv(find_dotenv())
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

def fetch_from_cloud():
    print("--- Fetching Silver Data from Supabase ---")
    response = supabase.table("hft_ticks").select("*").order("timestamp").execute()
    return pd.DataFrame(response.data)

# 2. FEATURE ENGINEERING (The "Gold" Transformation)
def prepare_data(df):
    # We focus on 'close_price' for prediction
    data = df[['close_price']].values
    
    # Scale data between 0 and 1 (Neural Networks perform better this way)
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_data = scaler.fit_transform(data)
    
    # Create "Sequences": Use last 60 mins of data to predict the next min
    X, y = [], []
    prediction_days = 60 
    
    for i in range(prediction_days, len(scaled_data)):
        X.append(scaled_data[i-prediction_days:i, 0])
        y.append(scaled_data[i, 0])
        
    return np.array(X), np.array(y), scaler

# 3. BUILD THE LSTM MODEL
df = fetch_from_cloud()
X, y, scaler = prepare_data(df)

# Reshape X for LSTM [samples, time steps, features]
X = np.reshape(X, (X.shape[0], X.shape[1], 1))

model = Sequential([
    LSTM(units=50, return_sequences=True, input_shape=(X.shape[1], 1)),
    Dropout(0.2), # Prevents the model from "memorizing" noise
    LSTM(units=50, return_sequences=False),
    Dropout(0.2),
    Dense(units=25),
    Dense(units=1) # The predicted price
])

model.compile(optimizer='adam', loss='mean_squared_error')

# 4. TRAINING
print("--- Training the Industry-Grade LSTM Model ---")
model.fit(X, y, epochs=10, batch_size=32)

# Save the model so we don't have to retrain every time
if not os.path.exists('models'): os.makedirs('models')
model.save('models/hft_btc_model.h5')
print("Model saved to models/hft_btc_model.h5")

# Generate a visual graph of the results
predictions = model.predict(X)
predictions = scaler.inverse_transform(predictions.reshape(-1, 1))
actual = scaler.inverse_transform(y.reshape(-1, 1))

import matplotlib.pyplot as plt
plt.figure(figsize=(12,6))
plt.plot(actual, label="Actual Price")
plt.plot(predictions, label="Predicted Price")
plt.title("BTC Price Prediction - HFT Project")
plt.legend()
plt.show() # This will open a window with the graph