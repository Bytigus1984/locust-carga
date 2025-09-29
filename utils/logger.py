import os
import json
from datetime import datetime
from pathlib import Path

class ExecutionLogger:
    def __init__(self, log_dir="logs"):
        """Inicializa o logger de execuções"""
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Nome do arquivo baseado na data atual
        today = datetime.now().strftime("%Y%m%d")
        self.log_file = self.log_dir / f"execucoes_{today}.log"
        
        # Inicializar arquivo se não existir
        if not self.log_file.exists():
            self._create_header()
    
    def _create_header(self):
        """Cria cabeçalho do arquivo de log"""
        header = f"""
=====================================
LOG DE EXECUÇÕES - {datetime.now().strftime("%d/%m/%Y")}
=====================================

Formato: [TIMESTAMP] [USUÁRIO] [CENÁRIO] [OPERAÇÃO] [STATUS] [ID_TRANSAÇÃO]

"""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            f.write(header)
    
    def log_execution_start(self, user_id, scenario):
        """Registra início de execução de um cenário"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        message = f"[{timestamp}] [{user_id}] [{scenario}] [INICIANDO] [INFO] Começando execução do cenário\n"
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(message)
    
    def log_operation(self, user_id, scenario, operation, status, transaction_id=None, response_time=None):
        """Registra uma operação individual"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Formatação do status
        status_icon = "✅" if status == "SUCESSO" else "❌" if status == "ERRO" else "⏳"
        
        # Informações adicionais
        extra_info = ""
        if transaction_id:
            extra_info += f" ID:{transaction_id}"
        if response_time:
            extra_info += f" Tempo:{response_time}ms"
        
        message = f"[{timestamp}] [{user_id}] [{scenario}] [{operation}] [{status_icon}{status}]{extra_info}\n"
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(message)
    
    def log_scenario_summary(self, user_id, scenario, total_operations, success_count, error_count):
        """Registra resumo do cenário"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        status = "CONCLUÍDO" if error_count == 0 else "ERRO"
        status_icon = "✅" if error_count == 0 else "❌"
        
        message = f"[{timestamp}] [{user_id}] [{scenario}] [RESUMO] [{status_icon}{status}] Total:{total_operations} Sucesso:{success_count} Erros:{error_count}\n"
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(message)
    
    def log_test_summary(self, total_users, scenarios_executed):
        """Registra resumo geral do teste"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        summary = f"""
[{timestamp}] [SISTEMA] [TESTE_COMPLETO] [FINALIZADO] ✅CONCLUÍDO
========================================
RESUMO DA EXECUÇÃO - {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
========================================
• Total de usuários: {total_users}
• Cenários executados: {', '.join(scenarios_executed)}
• Arquivos de log salvos em: {self.log_file}

"""
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(summary)
    
    def get_log_path(self):
        """Retorna o caminho do arquivo de log atual"""
        return str(self.log_file)