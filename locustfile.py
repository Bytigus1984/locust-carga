from locust import HttpUser, task, between, events
import json
import logging
from datetime import datetime
from utils.json_handler import JsonHandler
from utils.generators import generate_transmission_date, generate_nsu_terminal, generate_cardholder_name, generate_amount
import random
import time

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('reports/locust_test.log'),
        logging.StreamHandler()
    ]
)

class BaseFinancialUser(HttpUser):
    """Classe base para todos os cenários financeiros"""
    wait_time = between(1, 3)  # Espera entre 1-3 segundos entre requisições
    abstract = True  # Não inclui esta classe nos testes
    
    def on_start(self):
        """Executado quando um usuário inicia"""
        self.json_handler = JsonHandler()
        self.product_id = random.choice([6, 7, 8])  # IDs de produtos válidos
        self.brand_id = random.choice([3, 4, 5])    # IDs de marcas válidas
        self.timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            
    def _preencher_product_brand(self, payload):
        """Preenche productId e brandId no payload"""
        if "card" in payload:
            payload["card"]["productId"] = self.product_id
            payload["card"]["brandId"] = self.brand_id
        return payload

class TransacaoConfirmacaoUser(BaseFinancialUser):
    """Cenário 1: Transação + Confirmação"""
    
    @task
    def test_transacao_confirmacao(self):
        """Fluxo: transação + confirmação"""
        try:
            # Carregar e preparar payload de transação
            payload_trans = self.json_handler.load_default("transacao")
            payload_trans = self._preencher_product_brand(payload_trans)
            payload_alterado = self.json_handler.alter_variables(payload_trans)
            
            # Fazer transação
            with self.client.post(
                "/capture-terminal/api/v1/transactions/",
                json=payload_alterado,
                headers={"Content-Type": "application/json"},
                catch_response=True,
                name="[T+C] POST /transactions"
            ) as response:
                if response.status_code == 200:
                    response_data = response.json()
                    if response_data.get("statusCode") == 200:
                        transaction_id = response_data["data"]["transactionId"]
                        
                        # Fazer confirmação
                        payload_confirm = self.json_handler.load_default("confirmacao")
                        payload_confirm = self.json_handler.fill_confirmacao(
                            payload_confirm, payload_alterado, response_data
                        )
                        
                        with self.client.post(
                            "/capture-terminal/api/v1/transactions/confirm",
                            json=payload_confirm,
                            headers={"Content-Type": "application/json"},
                            catch_response=True,
                            name="[T+C] POST /confirm"
                        ) as confirm_response:
                            if confirm_response.status_code == 200:
                                confirm_data = confirm_response.json()
                                if confirm_data.get("statusCode") == 200:
                                    confirm_response.success()
                                    logging.info(f"[T+C] Sucesso: {transaction_id}")
                                else:
                                    confirm_response.failure(f"Confirmação falhou: {confirm_data}")
                            else:
                                confirm_response.failure(f"HTTP {confirm_response.status_code}")
                        
                        response.success()
                    else:
                        response.failure(f"API Error: {response_data}")
                else:
                    response.failure(f"HTTP {response.status_code}")
                    
        except Exception as e:
            logging.error(f"[T+C] Erro: {e}")

class TransacaoDesfazimentoUser(BaseFinancialUser):
    """Cenário 2: Transação + Desfazimento"""
    
    @task
    def test_transacao_desfazimento(self):
        """Fluxo: transação + desfazimento"""
        try:
            # Fazer transação primeiro
            payload_trans = self.json_handler.load_default("transacao")
            payload_trans = self._preencher_product_brand(payload_trans)
            payload_alterado = self.json_handler.alter_variables(payload_trans)
            
            response_trans = self.client.post(
                "/capture-terminal/api/v1/transactions/",
                json=payload_alterado,
                headers={"Content-Type": "application/json"},
                name="[T+D] POST /transactions"
            )
            
            if response_trans.status_code == 200:
                trans_data = response_trans.json()
                if trans_data.get("statusCode") == 200:
                    transaction_id = trans_data["data"]["transactionId"]
                    
                    # Fazer desfazimento diretamente
                    payload_desfaz = self.json_handler.load_default("desfazimento")
                    payload_desfaz = self.json_handler.fill_desfazimento(
                        payload_desfaz, payload_alterado, None, trans_data
                    )
                    
                    with self.client.post(
                        "/capture-terminal/api/v1/transactions/reversal",
                        json=payload_desfaz,
                        headers={"Content-Type": "application/json"},
                        catch_response=True,
                        name="[T+D] POST /reversal"
                    ) as desfaz_response:
                        if desfaz_response.status_code == 200:
                            desfaz_data = desfaz_response.json()
                            if desfaz_data.get("statusCode") == 200:
                                desfaz_response.success()
                                logging.info(f"[T+D] Sucesso: {transaction_id}")
                            else:
                                desfaz_response.failure(f"Desfazimento falhou: {desfaz_data}")
                        else:
                            desfaz_response.failure(f"HTTP {desfaz_response.status_code}")
                            
        except Exception as e:
            logging.error(f"[T+D] Erro: {e}")

class TransacaoConfirmacaoCancelamentoUser(BaseFinancialUser):
    """Cenário 3: Transação + Confirmação + Cancelamento"""
    
    @task
    def test_transacao_confirmacao_cancelamento(self):
        """Fluxo: transação + confirmação + cancelamento"""
        try:
            # Fazer transação primeiro
            payload_trans = self.json_handler.load_default("transacao")
            payload_trans = self._preencher_product_brand(payload_trans)
            payload_alterado = self.json_handler.alter_variables(payload_trans)
            
            response_trans = self.client.post(
                "/capture-terminal/api/v1/transactions/",
                json=payload_alterado,
                headers={"Content-Type": "application/json"},
                name="[T+C+Ca] POST /transactions"
            )
            
            if response_trans.status_code == 200:
                trans_data = response_trans.json()
                if trans_data.get("statusCode") == 200:
                    transaction_id = trans_data["data"]["transactionId"]
                    
                    # Confirmar transação
                    payload_confirm = self.json_handler.load_default("confirmacao")
                    payload_confirm = self.json_handler.fill_confirmacao(
                        payload_confirm, payload_alterado, trans_data
                    )
                    
                    confirm_response = self.client.post(
                        "/capture-terminal/api/v1/transactions/confirm",
                        json=payload_confirm,
                        headers={"Content-Type": "application/json"},
                        name="[T+C+Ca] POST /confirm"
                    )
                    
                    if confirm_response.status_code == 200:
                        confirm_data = confirm_response.json()
                        if confirm_data.get("statusCode") == 200:
                            # Fazer cancelamento
                            payload_cancel = self.json_handler.load_default("cancelamento")
                            payload_cancel = self.json_handler.fill_cancelamento(
                                payload_cancel, payload_alterado, trans_data
                            )
                            
                            with self.client.post(
                                "/capture-terminal/api/v1/transactions/cancel",
                                json=payload_cancel,
                                headers={"Content-Type": "application/json"},
                                catch_response=True,
                                name="[T+C+Ca] POST /cancel"
                            ) as cancel_response:
                                if cancel_response.status_code == 200:
                                    cancel_data = cancel_response.json()
                                    if cancel_data.get("statusCode") == 200:
                                        cancel_response.success()
                                        logging.info(f"[T+C+Ca] Sucesso: {transaction_id}")
                                    else:
                                        cancel_response.failure(f"Cancelamento falhou: {cancel_data}")
                                else:
                                    cancel_response.failure(f"HTTP {cancel_response.status_code}")
                                
        except Exception as e:
            logging.error(f"[T+C+Ca] Erro: {e}")

# Event listeners para estatísticas customizadas
@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    logging.info("🚀 Iniciando teste de carga das APIs financeiras")
    
@events.test_stop.add_listener  
def on_test_stop(environment, **kwargs):
    logging.info("✅ Teste de carga finalizado")
    
@events.request.add_listener
def on_request(request_type, name, response_time, response_length, response, context, exception, **kwargs):
    if exception:
        logging.error(f"❌ Falha na requisição {name}: {exception}")
    elif response_time > 2000:  # Log apenas requisições lentas (>2s)
        logging.warning(f"⚠️ Requisição lenta {name}: {response_time}ms")
