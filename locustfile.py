from locust import HttpUser, task, between, events
import json
import logging
import os
from datetime import datetime
from utils.json_handler import JsonHandler
from utils.generators import generate_transmission_date, generate_nsu_terminal, generate_cardholder_name, generate_amount
from utils.logger import ExecutionLogger
import random

# Carregar configurações de cenários se disponível
def load_scenario_config():
    """Carrega configurações dos cenários para modo headless"""
    try:
        if os.path.exists("config_scenarios.json"):
            with open("config_scenarios.json", 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get("scenarios", {})
    except:
        pass
    return {}

# Carregar configurações uma vez no início
_scenarios_config = load_scenario_config()

# Logger de execuções
execution_logger = ExecutionLogger()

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
        self.product_id = 6  # ID de produto fixo (conforme template)
        self.brand_id = 3   # ID de marca fixo (conforme template)
        self.timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        self.user_id = f"user_{random.randint(1000, 9999)}"
        self.task_executed = False  # Flag para controlar execução única
        self.scenario_name = self.__class__.__name__
        self.operations_count = 0
        self.success_count = 0
        self.error_count = 0
        
        # Garantir que as pastas existam
        os.makedirs("gerados", exist_ok=True)
        os.makedirs("responses", exist_ok=True)
            
    def _preencher_product_brand(self, payload):
        """Preenche productId e brandId no payload"""
        if "card" in payload:
            payload["card"]["productId"] = self.product_id
            payload["card"]["brandId"] = self.brand_id
        return payload
    
    def _save_payload(self, payload, operation_type, step="request"):
        """Salva payload gerado na pasta gerados"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            filename = f"{timestamp}_{self.user_id}_{operation_type}_{step}.json"
            filepath = os.path.join("gerados", filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
                
            logging.info(f"💾 Payload salvo: {filename}")
            return filename
        except Exception as e:
            logging.error(f"❌ Erro ao salvar payload: {e}")
            return None
    
    def _save_response(self, response_data, operation_type, status_code, step="response"):
        """Salva resposta da API na pasta responses"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            filename = f"{timestamp}_{self.user_id}_{operation_type}_{step}_{status_code}.json"
            filepath = os.path.join("responses", filename)
            
            # Preparar dados da resposta
            response_info = {
                "timestamp": timestamp,
                "status_code": status_code,
                "operation": operation_type,
                "user_id": self.user_id,
                "response_data": response_data
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(response_info, f, indent=2, ensure_ascii=False)
                
            logging.info(f"📥 Resposta salva: {filename}")
            return filename
        except Exception as e:
            logging.error(f"❌ Erro ao salvar resposta: {e}")
            return None
    
    def _log_operation_start(self, operation):
        """Registra início de uma operação"""
        execution_logger.log_operation(self.user_id, self.scenario_name, operation, "INICIANDO")
        
    def _log_operation_success(self, operation, transaction_id=None, response_time=None):
        """Registra sucesso de uma operação"""
        execution_logger.log_operation(self.user_id, self.scenario_name, operation, "SUCESSO", transaction_id, response_time)
        self.success_count += 1
        self.operations_count += 1
        
    def _log_operation_error(self, operation, error_msg=None):
        """Registra erro de uma operação"""
        execution_logger.log_operation(self.user_id, self.scenario_name, operation, "ERRO", error_msg)
        self.error_count += 1
        self.operations_count += 1
        
    def _log_scenario_complete(self):
        """Registra conclusão do cenário"""
        execution_logger.log_scenario_summary(self.user_id, self.scenario_name, self.operations_count, self.success_count, self.error_count)

class Transacao(BaseFinancialUser):
    """Cenário 1: Transação + Confirmação"""
    
    # Configurar fixed_count baseado no config
    transacao_config = _scenarios_config.get("transacao", {})
    if transacao_config.get("enabled", True):
        fixed_count = transacao_config.get("users", 1)
    else:
        fixed_count = 0
    
    @task
    def test_transacao_confirmacao(self):
        """Fluxo: transação + confirmação"""
        # Executar apenas uma vez
        if self.task_executed:
            self.stop()
            return
        
        self.task_executed = True
        logging.info(f"[Transação] Iniciando execução única para {self.user_id}")
        execution_logger.log_execution_start(self.user_id, "Transação")
        
        try:
            # Carregar e preparar payload de transação
            payload_trans = self.json_handler.load_default("transacao")
            payload_trans = self._preencher_product_brand(payload_trans)
            payload_alterado = self.json_handler.alter_variables(payload_trans)
            
            # Salvar payload da transação
            self._save_payload(payload_alterado, "transacao", "request")
            self._log_operation_start("TRANSACAO")
            
            # Fazer transação
            with self.client.post(
                "/capture-terminal/api/v1/transactions/",
                json=payload_alterado,
                headers={"Content-Type": "application/json"},
                catch_response=True,
                name="[Transação] POST /transactions"
            ) as response:
                # Salvar resposta da transação
                try:
                    response_data = response.json() if response.content else {"error": "Empty response"}
                except:
                    response_data = {"error": "Invalid JSON", "content": response.text}
                
                self._save_response(response_data, "transacao", response.status_code)
                
                if response.status_code == 200:
                    if response_data.get("statusCode") == 200:
                        transaction_id = response_data["data"]["transactionId"]
                        self._log_operation_success("TRANSACAO", transaction_id, response.elapsed.total_seconds() * 1000)
                        
                        # Fazer confirmação
                        payload_confirm = self.json_handler.load_default("confirmacao")
                        payload_confirm = self.json_handler.fill_confirmacao(
                            payload_confirm, payload_alterado, response_data
                        )
                        
                        # Salvar payload da confirmação
                        self._save_payload(payload_confirm, "confirmacao", "request")
                        self._log_operation_start("CONFIRMACAO")
                        
                        with self.client.post(
                            "/capture-terminal/api/v1/transactions/confirm",
                            json=payload_confirm,
                            headers={"Content-Type": "application/json"},
                            catch_response=True,
                            name="[Transação] POST /confirm"
                        ) as confirm_response:
                            # Salvar resposta da confirmação
                            try:
                                confirm_data = confirm_response.json() if confirm_response.content else {"error": "Empty response"}
                            except:
                                confirm_data = {"error": "Invalid JSON", "content": confirm_response.text}
                            
                            self._save_response(confirm_data, "confirmacao", confirm_response.status_code)
                            
                            if confirm_response.status_code == 200:
                                if confirm_data.get("statusCode") == 200:
                                    confirm_response.success()
                                    self._log_operation_success("CONFIRMACAO", transaction_id, confirm_response.elapsed.total_seconds() * 1000)
                                    logging.info(f"[Transação] Sucesso: {transaction_id}")
                                else:
                                    confirm_response.failure(f"Confirmação falhou: {confirm_data}")
                                    self._log_operation_error("CONFIRMACAO", f"API Error: {confirm_data}")
                            else:
                                confirm_response.failure(f"HTTP {confirm_response.status_code}")
                                self._log_operation_error("CONFIRMACAO", f"HTTP {confirm_response.status_code}")
                        
                        response.success()
                    else:
                        response.failure(f"API Error: {response_data}")
                        self._log_operation_error("TRANSACAO", f"API Error: {response_data}")
                else:
                    response.failure(f"HTTP {response.status_code}")
                    self._log_operation_error("TRANSACAO", f"HTTP {response.status_code}")
                    
        except Exception as e:
            logging.error(f"[Transação] Erro: {e}")
            self._log_operation_error("TRANSACAO", str(e))
        finally:
            self._log_scenario_complete()
            logging.info(f"[Transação] Finalizando usuário {self.user_id}")
            self.stop()

class Desfazimento(BaseFinancialUser):
    """Cenário 2: Transação + Desfazimento"""
    
    # Configurar fixed_count baseado no config
    desfaz_config = _scenarios_config.get("desfazimento", {})
    if desfaz_config.get("enabled", True):
        fixed_count = desfaz_config.get("users", 1)
    else:
        fixed_count = 0
    
    @task
    def test_transacao_desfazimento(self):
        """Fluxo: transação + desfazimento"""
        # Executar apenas uma vez
        if self.task_executed:
            self.stop()
            return
        
        self.task_executed = True
        logging.info(f"[Desfazimento] Iniciando execução única para {self.user_id}")
        execution_logger.log_execution_start(self.user_id, "Desfazimento")
        
        try:
            # Fazer transação primeiro
            payload_trans = self.json_handler.load_default("transacao")
            payload_trans = self._preencher_product_brand(payload_trans)
            payload_alterado = self.json_handler.alter_variables(payload_trans)
            
            # Salvar payload da transação
            self._save_payload(payload_alterado, "transacao", "request")
            self._log_operation_start("TRANSACAO")
            
            response_trans = self.client.post(
                "/capture-terminal/api/v1/transactions/",
                json=payload_alterado,
                headers={"Content-Type": "application/json"},
                name="[Desfazimento] POST /transactions"
            )
            
            # Salvar resposta da transação
            try:
                trans_data = response_trans.json() if response_trans.content else {"error": "Empty response"}
            except:
                trans_data = {"error": "Invalid JSON", "content": response_trans.text}
            
            self._save_response(trans_data, "transacao", response_trans.status_code)
            
            if response_trans.status_code == 200:
                if trans_data.get("statusCode") == 200:
                    transaction_id = trans_data["data"]["transactionId"]
                    self._log_operation_success("TRANSACAO", transaction_id, response_trans.elapsed.total_seconds() * 1000)
                    
                    # Fazer desfazimento diretamente
                    payload_desfaz = self.json_handler.load_default("desfazimento")
                    payload_desfaz = self.json_handler.fill_desfazimento(
                        payload_desfaz, payload_alterado, None, trans_data
                    )
                    
                    # Salvar payload do desfazimento
                    self._save_payload(payload_desfaz, "desfazimento", "request")
                    self._log_operation_start("DESFAZIMENTO")
                    
                    with self.client.post(
                        "/capture-terminal/api/v1/transactions/reversal",
                        json=payload_desfaz,
                        headers={"Content-Type": "application/json"},
                        catch_response=True,
                        name="[Desfazimento] POST /reversal"
                    ) as desfaz_response:
                        # Salvar resposta do desfazimento
                        try:
                            desfaz_data = desfaz_response.json() if desfaz_response.content else {"error": "Empty response"}
                        except:
                            desfaz_data = {"error": "Invalid JSON", "content": desfaz_response.text}
                        
                        self._save_response(desfaz_data, "desfazimento", desfaz_response.status_code)
                        
                        if desfaz_response.status_code == 200:
                            if desfaz_data.get("statusCode") == 200:
                                desfaz_response.success()
                                self._log_operation_success("DESFAZIMENTO", transaction_id, desfaz_response.elapsed.total_seconds() * 1000)
                                logging.info(f"[Desfazimento] Sucesso: {transaction_id}")
                            else:
                                desfaz_response.failure(f"Desfazimento falhou: {desfaz_data}")
                                self._log_operation_error("DESFAZIMENTO", f"API Error: {desfaz_data}")
                        else:
                            desfaz_response.failure(f"HTTP {desfaz_response.status_code}")
                            self._log_operation_error("DESFAZIMENTO", f"HTTP {desfaz_response.status_code}")
                else:
                    self._log_operation_error("TRANSACAO", f"API Error: {trans_data}")
            else:
                self._log_operation_error("TRANSACAO", f"HTTP {response_trans.status_code}")
                            
        except Exception as e:
            logging.error(f"[Desfazimento] Erro: {e}")
            self._log_operation_error("DESFAZIMENTO", str(e))
        finally:
            self._log_scenario_complete()
            logging.info(f"[Desfazimento] Finalizando usuário {self.user_id}")
            self.stop()

class Cancelamento(BaseFinancialUser):
    """Cenário 3: Transação + Confirmação + Cancelamento"""
    
    # Configurar fixed_count baseado no config
    cancel_config = _scenarios_config.get("cancelamento", {})
    if cancel_config.get("enabled", True):
        fixed_count = cancel_config.get("users", 1)
    else:
        fixed_count = 0
    
    @task
    def test_transacao_confirmacao_cancelamento(self):
        """Fluxo: transação + confirmação + cancelamento"""
        # Executar apenas uma vez
        if self.task_executed:
            self.stop()
            return
        
        self.task_executed = True
        logging.info(f"[Cancelamento] Iniciando execução única para {self.user_id}")
        execution_logger.log_execution_start(self.user_id, "Cancelamento")
        
        try:
            # Fazer transação primeiro
            payload_trans = self.json_handler.load_default("transacao")
            payload_trans = self._preencher_product_brand(payload_trans)
            payload_alterado = self.json_handler.alter_variables(payload_trans)
            
            # Salvar payload da transação
            self._save_payload(payload_alterado, "transacao", "request")
            self._log_operation_start("TRANSACAO")
            
            response_trans = self.client.post(
                "/capture-terminal/api/v1/transactions/",
                json=payload_alterado,
                headers={"Content-Type": "application/json"},
                name="[Cancelamento] POST /transactions"
            )
            
            # Salvar resposta da transação
            try:
                trans_data = response_trans.json() if response_trans.content else {"error": "Empty response"}
            except:
                trans_data = {"error": "Invalid JSON", "content": response_trans.text}
            
            self._save_response(trans_data, "transacao", response_trans.status_code)
            
            if response_trans.status_code == 200:
                if trans_data.get("statusCode") == 200:
                    transaction_id = trans_data["data"]["transactionId"]
                    
                    # Confirmar transação
                    payload_confirm = self.json_handler.load_default("confirmacao")
                    payload_confirm = self.json_handler.fill_confirmacao(
                        payload_confirm, payload_alterado, trans_data
                    )
                    
                    # Salvar payload da confirmação
                    self._save_payload(payload_confirm, "confirmacao", "request")
                    
                    confirm_response = self.client.post(
                        "/capture-terminal/api/v1/transactions/confirm",
                        json=payload_confirm,
                        headers={"Content-Type": "application/json"},
                        name="[Cancelamento] POST /confirm"
                    )
                    
                    # Salvar resposta da confirmação
                    try:
                        confirm_data = confirm_response.json() if confirm_response.content else {"error": "Empty response"}
                    except:
                        confirm_data = {"error": "Invalid JSON", "content": confirm_response.text}
                    
                    self._save_response(confirm_data, "confirmacao", confirm_response.status_code)
                    
                    if confirm_response.status_code == 200:
                        if confirm_data.get("statusCode") == 200:
                            # Fazer cancelamento
                            payload_cancel = self.json_handler.load_default("cancelamento")
                            payload_cancel = self.json_handler.fill_cancelamento(
                                payload_cancel, payload_alterado, trans_data
                            )
                            
                            # Salvar payload do cancelamento
                            self._save_payload(payload_cancel, "cancelamento", "request")
                            
                            with self.client.post(
                                "/capture-terminal/api/v1/transactions/cancel",
                                json=payload_cancel,
                                headers={"Content-Type": "application/json"},
                                catch_response=True,
                                name="[Cancelamento] POST /cancel"
                            ) as cancel_response:
                                # Salvar resposta do cancelamento
                                try:
                                    cancel_data = cancel_response.json() if cancel_response.content else {"error": "Empty response"}
                                except:
                                    cancel_data = {"error": "Invalid JSON", "content": cancel_response.text}
                                
                                self._save_response(cancel_data, "cancelamento", cancel_response.status_code)
                                
                                if cancel_response.status_code == 200:
                                    if cancel_data.get("statusCode") == 200:
                                        cancel_response.success()
                                        logging.info(f"[Cancelamento] Sucesso: {transaction_id}")
                                    else:
                                        cancel_response.failure(f"Cancelamento falhou: {cancel_data}")
                                else:
                                    cancel_response.failure(f"HTTP {cancel_response.status_code}")
                                
        except Exception as e:
            logging.error(f"[Cancelamento] Erro: {e}")
        finally:
            logging.info(f"[Cancelamento] Finalizando usuário {self.user_id}")
            self.stop()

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
