import requests
import json
import os
import logging
from datetime import datetime

class ApiCaller:
    def __init__(self):
        self.endpoints = {
            "transacao": "https://k8s-hml.acquirer.fitbank.com.br/capture-terminal/api/v1/transactions/",
            "confirmacao": "https://k8s-hml.acquirer.fitbank.com.br/capture-terminal/api/v1/transactions/confirm",
            "cancelamento": "https://k8s-hml.acquirer.fitbank.com.br/capture-terminal/api/v1/transactions/cancel",
            "desfazimento": "https://k8s-hml.acquirer.fitbank.com.br/capture-terminal/api/v1/transactions/reversal"
        }

    def call_api(self, process, payload):
        """Faz chamada POST para a API correspondente. Retorna dict com sucesso ou erro."""
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(self.endpoints[process], json=payload, headers=headers, timeout=60)
            response_json = response.json()
            response.raise_for_status()
            if response_json.get("statusCode") != 200 or response_json.get("data", {}).get("responseCode") != "00":
                return {"error": True, "response": response_json}
            return response_json
        except Exception as e:
            try:
                error_json = response.json() if 'response' in locals() else {"error": str(e)}
            except Exception:
                error_json = {"error": str(e)}
            logging.error(f"Erro na chamada da API {process}: {e}")
            return {"error": True, "response": error_json}

    def save_response(self, response, process, timestamp):
        """Salva resposta da API em responses/."""
        file_path = os.path.join("responses", f"resposta_api_{process}_{timestamp}.json")
        try:
            os.makedirs("responses", exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(response, f, indent=4, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Erro ao salvar resposta da API {process}: {e}")
            raise
