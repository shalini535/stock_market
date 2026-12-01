from flask import Blueprint, request, jsonify
from model.lstm_model import train_and_predict

prediction_bp = Blueprint('prediction', __name__)

@prediction_bp.route('/predict', methods=['POST'])
def predict():
    data = request.json
    stock = data.get('stock')

    predictions, next_day = train_and_predict(stock)

    signal = "HOLD"
    if next_day > predictions[-1][0]:
        signal = "BUY"
    elif next_day < predictions[-1][0]:
        signal = "SELL"

    return jsonify({
        "next_day_price": next_day,
        "signal": signal,
        "predictions": predictions[-10:]
    })