import json
import os
from datetime import datetime
from utils.generators import generate_transmission_date, generate_nsu_terminal, generate_cardholder_name, generate_amount
import logging
from typing import Any, Dict

class JsonHandler:
    @staticmethod
    def fill_desfazimento(payload_default: Dict[str, Any], payload_transacao: Dict[str, Any], api_response_confirmacao: Dict[str, Any], api_response_transacao: Dict[str, Any]) -> Dict[str, Any]:
        """
        Preenche JSON de desfazimento com dados da transação, resposta da confirmação (opcional) e resposta da transação.
        Retorna novo payload, não altera o original.
        """
        try:
            payload = json.loads(json.dumps(payload_default))  # Deep copy
            data_confirmacao = api_response_confirmacao.get("data", {}) if api_response_confirmacao else {}
            data_transacao = api_response_transacao.get("data", {})
            # Corrige NsuTerminal/nsuTerminal no payload principal
            if "NsuTerminal" in payload:
                payload["NsuTerminal"] = payload_transacao.get("payment", {}).get("nsuTerminal")
            if "nsuTerminal" in payload:
                payload["nsuTerminal"] = payload_transacao.get("payment", {}).get("nsuTerminal")
            # Preenche corretamente terminalTransactionId
            terminal_transaction_id = data_transacao.get("terminalTransactionId")
            payload["terminalTransactionId"] = terminal_transaction_id
            payload["transmissionDate"] = payload_transacao.get("transmissionDate")
            transaction_original = payload.get("transactionOriginal", {})
            transaction_original["transactionId"] = data_confirmacao.get("transactionId") if data_confirmacao else data_transacao.get("transactionId")
            transaction_original["nsuTerminal"] = payload_transacao.get("payment", {}).get("nsuTerminal")
            transaction_original["amount"] = payload_transacao.get("payment", {}).get("amount")
            transaction_original["transmissionDate"] = payload_transacao.get("transmissionDate")
            transaction_original["authorizationCode"] = data_confirmacao.get("authorizationCode") if data_confirmacao else data_transacao.get("authorizationCode")
            transaction_original["responseCode"] = data_confirmacao.get("responseCode") if data_confirmacao else data_transacao.get("responseCode")
            payload["transactionOriginal"] = transaction_original
            return payload
        except Exception as e:
            logging.error(f"Erro ao preencher payload de desfazimento: {e}")
            raise
    @staticmethod
    def fill_cancelamento(payload_default: Dict[str, Any], payload_transacao: Dict[str, Any], api_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Preenche JSON de cancelamento com dados da transação e resposta da API.
        Retorna novo payload, não altera o original.
        """
        try:
            payload = json.loads(json.dumps(payload_default))  # Deep copy
            data = api_response.get("data", {})
            # Corrige NsuTerminal/nsuTerminal no payload principal
            if "NsuTerminal" in payload:
                payload["NsuTerminal"] = payload_transacao.get("payment", {}).get("nsuTerminal")
            if "nsuTerminal" in payload:
                payload["nsuTerminal"] = payload_transacao.get("payment", {}).get("nsuTerminal")
            payload["terminalTransactionId"] = data.get("terminalTransactionId")
            payload["transmissionDate"] = payload_transacao.get("transmissionDate")
            transaction_original = payload.get("transactionOriginal", {})
            transaction_original["transactionId"] = data.get("transactionId")
            transaction_original["nsuTerminal"] = payload_transacao.get("payment", {}).get("nsuTerminal")
            transaction_original["amount"] = payload_transacao.get("payment", {}).get("amount")
            transaction_original["transmissionDate"] = payload_transacao.get("transmissionDate")
            transaction_original["authorizationCode"] = data.get("authorizationCode")
            transaction_original["responseCode"] = data.get("responseCode")
            payload["transactionOriginal"] = transaction_original
            return payload
        except Exception as e:
            logging.error(f"Erro ao preencher payload de cancelamento: {e}")
            raise
    """
    Handler para operações de JSON: carregar, alterar, preencher confirmação, salvar e comparar dados.
    """

    @staticmethod
    def load_default(process: str) -> Dict[str, Any]:
        """Carrega JSON default de defaults/ para o processo informado."""
        file_path = os.path.join("defaults", f"payload_default_{process}.json")
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Erro ao carregar JSON default para {process}: {e}")
            raise

    @staticmethod
    def alter_variables(payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Retorna um novo payload de transação com variáveis alteradas.
        Não altera o objeto original.
        """
        try:
            new_payload = json.loads(json.dumps(payload))  # Deep copy
            new_payload["transmissionDate"] = generate_transmission_date()
            new_payload["payment"]["nsuTerminal"] = generate_nsu_terminal()
            new_payload["card"]["cardHolder"]["name"] = generate_cardholder_name()
            new_payload["payment"]["amount"] = generate_amount()
            return new_payload
        except Exception as e:
            logging.error(f"Erro ao alterar variáveis do payload: {e}")
            raise

    @staticmethod
    def fill_confirmacao(payload_default: Dict[str, Any], payload_transacao: Dict[str, Any], api_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Preenche JSON de confirmação com dados da transação e resposta da API.
        Retorna novo payload, não altera o original.
        """
        try:
            payload = json.loads(json.dumps(payload_default))  # Deep copy
            data = api_response.get("data", {})
            payload["transmissionDate"] = payload_transacao.get("transmissionDate")
            payload["terminalTransactionId"] = data.get("terminalTransactionId")
            payload["nsuTerminal"] = payload_transacao.get("payment", {}).get("nsuTerminal")
            transaction_original = payload.get("transactionOriginal", {})
            transaction_original["transactionId"] = data.get("transactionId")
            transaction_original["transmissionDate"] = payload_transacao.get("transmissionDate")
            transaction_original["merchantId"] = payload_transacao.get("merchant", {}).get("merchantId")
            transaction_original["nsuTerminal"] = payload_transacao.get("payment", {}).get("nsuTerminal")
            transaction_original["amount"] = payload_transacao.get("payment", {}).get("amount")
            transaction_original["authorizationCode"] = data.get("authorizationCode")
            transaction_original["responseCode"] = data.get("responseCode")
            payload["transactionOriginal"] = transaction_original
            return payload
        except Exception as e:
            logging.error(f"Erro ao preencher payload de confirmação: {e}")
            raise

    @staticmethod
    def save_altered(payload: Dict[str, Any], process: str, timestamp: str) -> None:
        """Salva JSON alterado em gerados/."""
        file_path = os.path.join("gerados", f"payload_alterado_{process}_{timestamp}.json")
        try:
            os.makedirs("gerados", exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(payload, f, indent=4, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Erro ao salvar JSON alterado para {process}: {e}")
            raise
