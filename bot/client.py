import os
import time
import urllib.parse
import hmac
import hashlib
import logging
import requests

logger = logging.getLogger(__name__)

class BinanceClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self):
        self.api_key = os.environ.get('BINANCE_API_KEY')
        self.api_secret = os.environ.get('BINANCE_API_SECRET')
        self._time_offset = self._get_server_time_offset()

    def _get_server_time_offset(self):
        try:
            url = f"{self.BASE_URL}/fapi/v1/time"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            server_time = response.json().get("serverTime")
            if server_time:
                offset = server_time - int(time.time() * 1000)
                logger.info(f"Server time offset: {offset}ms")
                return offset
            else:
                logger.warning("serverTime field missing in response, defaulting offset to 0")
                return 0
        except Exception as e:
            logger.warning(f"Failed to fetch server time, defaulting offset to 0 | {str(e)}")
            return 0

    def send_signed_request(self, method, endpoint, params):
        params['timestamp'] = int(time.time() * 1000) + self._time_offset
        params['recvWindow'] = 5000

        query_string = urllib.parse.urlencode(params)
        
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        signed_query_string = f"{query_string}&signature={signature}"
        url = f"{self.BASE_URL}{endpoint}"

        headers = {
            'X-MBX-APIKEY': self.api_key,
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        # Log request without secret or signature
        log_params = {k: v for k, v in params.items()}
        logger.info(f"API request sent | endpoint: {endpoint} | method: {method} | params: {log_params}")

        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            data=signed_query_string
        )

        # Log response
        try:
            resp_body = response.text
            truncated_body = resp_body[:500] + ('...' if len(resp_body) > 500 else '')
            logger.info(f"API response received | status: {response.status_code} | body: {truncated_body}")
        except Exception:
            pass

        try:
            response.raise_for_status()
        except requests.HTTPError as e:
            err_msg = ""
            try:
                err_data = response.json()
                err_msg = err_data.get("msg", "")
            except Exception:
                pass
            logger.error(f"API error ({response.status_code}) | body: {response.text}")
            if err_msg:
                e.binance_msg = err_msg
            raise e
        except requests.ConnectionError as e:
            logger.error(f"Network failure | {e.__class__.__name__}: {str(e)}")
            raise e
        except requests.Timeout as e:
            logger.error(f"Network failure | {e.__class__.__name__}: {str(e)}")
            raise e

        return response.json()
