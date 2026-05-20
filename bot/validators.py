import os

class ValidationError(Exception):
    pass

def validate_env():
    api_key = os.environ.get('BINANCE_API_KEY')
    api_secret = os.environ.get('BINANCE_API_SECRET')
    
    if not api_key or not api_key.strip():
        raise ValidationError("BINANCE_API_KEY environment variable is missing or empty")
    
    if not api_secret or not api_secret.strip():
        raise ValidationError("BINANCE_API_SECRET environment variable is missing or empty")

def validate_all(args):
    # R7
    validate_env()
    
    # R1
    if not args.symbol or len(args.symbol) < 4 or not args.symbol.isalnum() or not args.symbol.isupper():
        raise ValidationError("symbol: must be non-empty, uppercase-only, alphanumeric, min 4 chars")
    
    # R2
    if not args.side or args.side.upper() not in {"BUY", "SELL"}:
        raise ValidationError("side: must be exactly 'BUY' or 'SELL'")
    
    # R3
    if not args.order_type or args.order_type.upper() not in {"MARKET", "LIMIT", "STOP"}:
        raise ValidationError("order_type: must be in {'MARKET', 'LIMIT', 'STOP'}")
    
    order_type = args.order_type.upper()
    
    # R4
    try:
        qty = float(args.quantity)
        if qty <= 0 or qty > 1000:
            raise ValueError
    except (TypeError, ValueError):
        raise ValidationError("quantity: must parse as float, must be > 0, must be <= 1000")
        
    # R5
    if order_type in {"LIMIT", "STOP"}:
        if args.price is None:
            raise ValidationError("price: required if order_type in {LIMIT, STOP}")
        try:
            price = float(args.price)
            if price <= 0:
                raise ValueError
        except (TypeError, ValueError):
            raise ValidationError("price: must parse as float and be > 0")
    else:
        if args.price is not None:
            raise ValidationError("price: must be absent or None for MARKET")
            
    # R6
    if order_type == "STOP":
        if args.stop_price is None:
            raise ValidationError("stop_price: required if order_type == STOP")
        try:
            stop_price = float(args.stop_price)
            price = float(args.price)
            if not (price > stop_price > 0):
                raise ValueError
        except (TypeError, ValueError):
            raise ValidationError("stop_price: must parse as float and be > stop_price > 0")
    else:
        if args.stop_price is not None:
            raise ValidationError("stop_price: must be absent for MARKET and LIMIT")
