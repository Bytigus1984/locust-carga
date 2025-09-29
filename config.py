import os
from datetime import datetime, timezone, timedelta

# Configurações da API para testes de carga
API_CONFIG = {
    "base_url": os.getenv("API_BASE_URL", "https://k8s-hml.acquirer.fitbank.com.br"),
    "endpoints": {
        "transacao": "/capture-terminal/api/v1/transactions/",
        "confirmacao": "/capture-terminal/api/v1/transactions/confirm",
        "cancelamento": "/capture-terminal/api/v1/transactions/cancel",
        "desfazimento": "/capture-terminal/api/v1/transactions/reversal"
    },
    "timeout": 15,
    "headers": {"Content-Type": "application/json"}
}

# Configurações do Locust
LOCUST_CONFIG = {
    "host": API_CONFIG["base_url"],
    "users": int(os.getenv("LOCUST_USERS", "10")),
    "spawn_rate": int(os.getenv("LOCUST_SPAWN_RATE", "2")),
    "run_time": os.getenv("LOCUST_RUN_TIME", "5m"),
    "min_wait": int(os.getenv("LOCUST_MIN_WAIT", "1000")),
    "max_wait": int(os.getenv("LOCUST_MAX_WAIT", "3000"))
}

# Configuração de logging para testes
LOG_CONFIG = {
    "level": os.getenv("LOG_LEVEL", "INFO"),
    "format": "%(asctime)s - %(levelname)s - %(message)s",
    "file": "reports/locust_test.log"
}

# IDs válidos para testes
TEST_DATA = {
    "product_ids": [6, 7, 8],
    "brand_ids": [3, 4, 5],
    "terminal_ids": ["75", "76", "77"]
}

# Configurações de retry para APIs instáveis
RETRY_CONFIG = {
    "max_retries": int(os.getenv("MAX_RETRIES", "3")),
    "retry_delay": int(os.getenv("RETRY_DELAY", "2")),
    "retry_status_codes": [500, 502, 503, 504, 429]
}
