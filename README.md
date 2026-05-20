# Trading Bot

A Python application to place MARKET, LIMIT, and STOP orders on the Binance Futures Testnet (USDT-M).

## Prerequisites
- Python 3.10+
- See `requirements.txt` for dependencies (includes `requests` and `Flask`).

## Installation
1. Clone the repository or extract the zip file.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration
1. Register and activate a [Binance Futures Testnet account](https://testnet.binancefuture.com).
2. Generate API credentials (API Key and Secret).
3. Set your credentials as environment variables:
   - **Linux/macOS:**
     ```bash
     export BINANCE_API_KEY="your_api_key_here"
     export BINANCE_API_SECRET="your_api_secret_here"
     ```
   - **Windows (Command Prompt):**
     ```cmd
     set BINANCE_API_KEY=your_api_key_here
     set BINANCE_API_SECRET=your_api_secret_here
     ```
   - **Windows (PowerShell):**
     ```powershell
     $env:BINANCE_API_KEY="your_api_key_here"
     $env:BINANCE_API_SECRET="your_api_secret_here"
     ```

## Usage Examples

Run the bot via `cli.py` passing the required arguments.

**1. Place a MARKET BUY Order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**2. Place a MARKET SELL Order:**
```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.05
```

**3. Place a LIMIT BUY Order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 45000.00
```

**4. Place a STOP SELL Order:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP --quantity 0.001 --price 44000.00 --stop-price 44500.00
```

## Web UI Dashboard (Bonus Feature)

In addition to the CLI, this bot includes a Flask-based Web Dashboard. 

To run the Web UI:
```bash
python app.py
```
Then navigate to `http://localhost:5000` in your browser. 
From the dashboard you can place MARKET, LIMIT, and STOP orders using a graphical interface and view a live-updating stream of the `trading_bot.log` right on the page.

## Order Types Supported
- **MARKET**: Executes immediately at the best available market price.
- **LIMIT**: Executes at the specified limit `--price` or better (time in force: GTC).
- **STOP** (Bonus): A Conditional Stop-Limit order that is triggered at `--stop-price` and executed as a limit order at `--price` (time in force: GTC). 
  *Note: Binance Futures routes these conditional orders to the `/fapi/v1/algoOrder` endpoint as of their recent API updates. The bot handles this routing and parameter mapping (e.g. `triggerPrice`) automatically under the hood.*

## Log File Location
Logs are automatically written to `trading_bot.log` in the root directory of the project. A Rotating File Handler is used, limiting the file size to 5 MB with up to 3 backups.

## Assumptions
- The bot automatically syncs with Binance server time via a `/fapi/v1/time` call on startup, so local clock drift is handled transparently.
- The supplied `--symbol` must be valid on the Binance Futures Testnet (e.g., BTCUSDT).
- The user has sufficient margin in their testnet account to place the orders.

## Sample Log Output

Below are examples of the internal logs generated in `trading_bot.log` during order execution:

**MARKET Order:**
```text
2026-05-21 01:14:00,102 | INFO     | bot.client | Server time offset: -9943ms
2026-05-21 01:14:00,215 | INFO     | bot.client | API request sent | endpoint: /fapi/v1/order | method: POST | params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': '0.001', 'timestamp': 1779306235659, 'recvWindow': 5000}
2026-05-21 01:14:00,318 | INFO     | bot.client | API response received | status: 200 | body: {"orderId":13169396899,"symbol":"BTCUSDT","status":"NEW","clientOrderId":"36RzirCZSh0ZLb9wD05fk7","price":"0.00","avgPrice":"0.00","origQty":"0.0010","executedQty":"0.0000"}
```

**LIMIT Order:**
```text
2026-05-21 01:03:07,725 | INFO     | bot.client | Server time offset: -9829ms
2026-05-21 01:03:07,812 | INFO     | bot.client | API request sent | endpoint: /fapi/v1/order | method: POST | params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'LIMIT', 'quantity': '0.001', 'price': '45000.00', 'timeInForce': 'GTC', 'timestamp': 1779305584443, 'recvWindow': 5000}
2026-05-21 01:03:07,955 | INFO     | bot.client | API response received | status: 200 | body: {"orderId":13169352922,"symbol":"BTCUSDT","status":"NEW","clientOrderId":"x9ZabCdEFg12","price":"45000.00","avgPrice":"0.00","origQty":"0.0010","executedQty":"0.0000"}
```
