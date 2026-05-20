import argparse
import sys
import io
import json

# Force UTF-8 output to prevent UnicodeEncodeError on Windows terminals
if isinstance(sys.stdout.buffer, io.BufferedWriter):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import requests
import logging
from bot.logging_config import setup_logging
from bot.validators import validate_all, ValidationError
from bot.orders import place_order

logger = logging.getLogger(__name__)

def print_request(args):
    print("┌─────────────────────────────────────┐")
    print("│           ORDER REQUEST             │")
    print("├─────────────────────────────────────┤")
    print(f"│ Symbol     : {args.symbol.upper():<23}│")
    print(f"│ Side       : {args.side.upper():<23}│")
    print(f"│ Type       : {args.order_type.upper():<23}│")
    print(f"│ Quantity   : {float(args.quantity):<23.3f}│")
    
    if args.order_type.upper() in {"LIMIT", "STOP"}:
        price_str = f"{float(args.price):.2f}"
    else:
        price_str = "N/A"
    print(f"│ Price      : {price_str:<23}│")
    
    if args.order_type.upper() == "STOP":
        stop_str = f"{float(args.stop_price):.2f}"
        print(f"│ Stop Price : {stop_str:<23}│")
        
    print("└─────────────────────────────────────┘")
    print()

def print_response(resp):
    print("┌─────────────────────────────────────┐")
    print("│           ORDER RESPONSE            │")
    print("├─────────────────────────────────────┤")
    print(f"│ Order ID   : {resp.get('orderId', 'N/A'):<23}│")
    print(f"│ Status     : {resp.get('status', 'N/A'):<23}│")
    
    exec_qty_raw = resp.get('executedQty', 0)
    try:
        exec_qty = float(exec_qty_raw)
    except:
        exec_qty = 0.0
    print(f"│ Exec Qty   : {exec_qty:<23.3f}│")
    
    avg_price_raw = resp.get('avgPrice', '0')
    try:
        avg_price = float(avg_price_raw)
        avg_price_str = f"{avg_price:.2f}" if avg_price > 0 else "N/A"
    except:
        avg_price_str = "N/A"
        
    print(f"│ Avg Price  : {avg_price_str:<23}│")
    print("└─────────────────────────────────────┘")
    print("✓ Order placed successfully.")

def main():
    setup_logging()
    
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot")
    parser.add_argument("--symbol", type=str, required=True, help="Trading symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str, required=True, help="BUY or SELL")
    parser.add_argument("--type", type=str, required=True, dest="order_type", help="MARKET, LIMIT, or STOP")
    parser.add_argument("--quantity", type=float, required=True, help="Order quantity")
    parser.add_argument("--price", type=float, default=None, help="Order price (for LIMIT and STOP)")
    parser.add_argument("--stop-price", type=float, default=None, dest="stop_price", help="Stop price (for STOP)")
    
    args = parser.parse_args()
    
    try:
        validate_all(args)
    except ValidationError as e:
        logger.warning(f"Validation failure | {str(e)}")
        print(f"✗ [Validation Error]: {str(e)}", file=sys.stderr)
        sys.exit(1)
        
    print_request(args)
    
    try:
        resp = place_order(args)
        print_response(resp)
    except ValidationError as e:
        logger.warning(f"Validation failure | {str(e)}")
        print(f"✗ [Validation Error]: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except requests.HTTPError as e:
        binance_msg = getattr(e, 'binance_msg', str(e))
        print(f"✗ [HTTP Error]: {binance_msg}", file=sys.stderr)
        sys.exit(1)
    except requests.ConnectionError as e:
        print(f"✗ [Connection Error]: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except requests.Timeout as e:
        print(f"✗ [Timeout Error]: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        logger.error(f"Unexpected exception | json.JSONDecodeError: {str(e)}", exc_info=True)
        print(f"✗ [JSON Decode Error]: Failed to decode response JSON", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected exception | {e.__class__.__name__}: {str(e)}", exc_info=True)
        print(f"✗ [Unexpected Error]: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
