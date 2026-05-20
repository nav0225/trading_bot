from bot.client import BinanceClient

def place_order(args):
    client = BinanceClient()
    order_type = args.order_type.upper()
    
    if order_type == "MARKET":
        return place_market_order(client, args)
    elif order_type == "LIMIT":
        return place_limit_order(client, args)
    elif order_type == "STOP":
        return place_stop_limit_order(client, args)
    else:
        raise ValueError(f"Unsupported order type: {order_type}")

def place_market_order(client, args):
    params = {
        "symbol": args.symbol.upper(),
        "side": args.side.upper(),
        "type": "MARKET",
        "quantity": f"{float(args.quantity):.3f}"
    }
    return client.send_signed_request("POST", "/fapi/v1/order", params)

def place_limit_order(client, args):
    params = {
        "symbol": args.symbol.upper(),
        "side": args.side.upper(),
        "type": "LIMIT",
        "quantity": f"{float(args.quantity):.3f}",
        "price": f"{float(args.price):.2f}",
        "timeInForce": "GTC"
    }
    return client.send_signed_request("POST", "/fapi/v1/order", params)

def place_stop_limit_order(client, args):
    params = {
        "symbol": args.symbol.upper(),
        "side": args.side.upper(),
        "algoType": "CONDITIONAL",
        "type": "STOP",
        "quantity": f"{float(args.quantity):.3f}",
        "price": f"{float(args.price):.2f}",
        "triggerPrice": f"{float(args.stop_price):.2f}",
        "timeInForce": "GTC"
    }
    resp = client.send_signed_request("POST", "/fapi/v1/algoOrder", params)
    
    # Normalize Algo Order response to match Standard Order response structure
    if "algoId" in resp and "orderId" not in resp:
        resp["orderId"] = resp["algoId"]
    if "algoStatus" in resp and "status" not in resp:
        resp["status"] = resp["algoStatus"]
        
    return resp
