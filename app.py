import os
import argparse
from flask import Flask, render_template, request, jsonify
from bot.logging_config import setup_logging
from bot.validators import validate_all, ValidationError
from bot.orders import place_order
import requests

app = Flask(__name__)

# Run setup_logging at startup
setup_logging()

class MockArgs:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/order', methods=['POST'])
def handle_order():
    data = request.json
    
    # Map input to args-like object for validators and orders
    args = MockArgs(
        symbol=data.get('symbol', ''),
        side=data.get('side', ''),
        order_type=data.get('order_type', ''),
        quantity=data.get('quantity'),
        price=data.get('price') if data.get('price') else None,
        stop_price=data.get('stop_price') if data.get('stop_price') else None
    )
    
    try:
        validate_all(args)
        resp = place_order(args)
        return jsonify({
            "status": "success",
            "data": {
                "orderId": resp.get('orderId', 'N/A'),
                "status": resp.get('status', 'N/A'),
                "executedQty": resp.get('executedQty', 0),
                "avgPrice": resp.get('avgPrice', '0')
            }
        })
    except ValidationError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except requests.HTTPError as e:
        binance_msg = getattr(e, 'binance_msg', str(e))
        return jsonify({"status": "error", "message": f"Binance API Error: {binance_msg}"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/logs', methods=['GET'])
def get_logs():
    log_file = os.path.join(os.path.dirname(__file__), 'trading_bot.log')
    if not os.path.exists(log_file):
        return jsonify({"logs": []})
        
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            return jsonify({"logs": lines[-20:]})
    except Exception as e:
        return jsonify({"logs": [f"Error reading logs: {str(e)}"]})

if __name__ == '__main__':
    app.run(debug=False, port=5000)
