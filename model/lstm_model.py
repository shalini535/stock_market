import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, LSTM

def get_stock_data(stock):
    data = yf.download(stock, start='2015-01-01', end='2024-01-01')
    return data

def preprocess_data(data):
    data = data[['Close']]
    scaler = MinMaxScaler(feature_range=(0,1))
    scaled_data = scaler.fit_transform(data)
    return scaled_data, scaler

def create_dataset(dataset, time_step=60):
    X, Y = [], []
    for i in range(len(dataset)-time_step-1):
        X.append(dataset[i:(i+time_step), 0])
        Y.append(dataset[i+time_step, 0])
    return np.array(X), np.array(Y)

def build_model():
    model = Sequential()
    model.add(LSTM(50, return_sequences=True, input_shape=(60,1)))
    model.add(LSTM(50))
    model.add(Dense(25))
    model.add(Dense(1))
    model.compile(optimizer='adam', loss='mean_squared_error')
    return model

def train_and_predict(stock):
    data = get_stock_data(stock)
    scaled_data, scaler = preprocess_data(data)

    train_size = int(len(scaled_data)*0.8)
    train_data = scaled_data[:train_size]
    test_data = scaled_data[train_size:]

    X_train, y_train = create_dataset(train_data)
    X_test, y_test = create_dataset(test_data)

    X_train = X_train.reshape(X_train.shape[0], X_train.shape[1], 1)
    X_test = X_test.reshape(X_test.shape[0], X_test.shape[1], 1)

    model = build_model()
    model.fit(X_train, y_train, epochs=5, batch_size=32)

    predictions = model.predict(X_test)
    predictions = scaler.inverse_transform(predictions)

    last_60 = scaled_data[-60:]
    last_60 = last_60.reshape(1,60,1)
    next_day = model.predict(last_60)
    next_day = scaler.inverse_transform(next_day)

    return predictions.tolist(), float(next_day[0][0])