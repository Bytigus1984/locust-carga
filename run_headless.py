#!/usr/bin/env python3
"""
Script para executar testes de carga em modo headless com configuração personalizada
"""

import json
import subprocess
import sys
import os
from datetime import datetime

def load_scenario_config(config_file="config_scenarios.json"):
    """Carrega configurações dos cenários"""
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Arquivo {config_file} não encontrado!")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Erro ao ler JSON: {e}")
        return None

def get_enabled_scenarios(config):
    """Retorna lista de cenários habilitados"""
    scenarios = config.get("scenarios", {})
    enabled = []
    
    for scenario_name, scenario_config in scenarios.items():
        if scenario_config.get("enabled", False):
            enabled.append(scenario_name.capitalize())
    
    return enabled

def calculate_total_users(config):
    """Usa o total_users configurado, não a soma dos cenários"""
    test_config = config.get("test_config", {})
    configured_total = test_config.get("total_users", 0)
    
    # Se não houver total_users configurado, soma os cenários
    if configured_total > 0:
        return configured_total
    
    # Fallback: soma dos cenários habilitados
    total = 0
    scenarios = config.get("scenarios", {})
    for scenario_name, scenario_config in scenarios.items():
        if scenario_config.get("enabled", False):
            total += scenario_config.get("users", 0)
    
    return total

def run_headless_test(config_file="config_scenarios.json"):
    """Executa teste em modo headless"""
    
    print("🚀 Iniciando teste de carga em modo headless...")
    print("=" * 60)
    
    # Carregar configuração
    config = load_scenario_config(config_file)
    if not config:
        return False
    
    # Extrair configurações
    test_config = config.get("test_config", {})
    host = test_config.get("host", "http://localhost")
    spawn_rate = test_config.get("spawn_rate", 1)
    run_time = test_config.get("run_time", "30s")  # Tempo curto para execução única
    
    # Calcular usuários e cenários
    enabled_scenarios = get_enabled_scenarios(config)
    total_users = calculate_total_users(config)
    
    if not enabled_scenarios:
        print("❌ Nenhum cenário habilitado!")
        return False
    
    # Mostrar configuração
    print(f"🎯 Host: {host}")
    print(f"👥 Total de usuários: {total_users}")
    print(f"⚡ Taxa de spawn: {spawn_rate} usuários/segundo")
    print(f"⏱️  Tempo de execução: {run_time}")
    print(f"📋 Cenários habilitados: {', '.join(enabled_scenarios)}")
    
    print("\n📊 Distribuição por cenário:")
    scenarios = config.get("scenarios", {})
    for scenario_name, scenario_config in scenarios.items():
        if scenario_config.get("enabled", False):
            users = scenario_config.get("users", 0)
            desc = scenario_config.get("description", "")
            print(f"  • {scenario_name.capitalize()}: {users} usuários - {desc}")
    
    print("\n" + "=" * 60)
    
    # Preparar comando
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"reports/report_{timestamp}.html"
    csv_file = f"reports/stats_{timestamp}"
    
    # Garantir que a pasta reports existe
    os.makedirs("reports", exist_ok=True)
    
    # Construir comando do Locust
    cmd = [
        "python", "-m", "locust",
        "--headless",
        "--users", str(total_users),
        "--spawn-rate", str(spawn_rate),
        "--run-time", run_time,
        "--host", host,
        "--html", report_file,
        "--csv", csv_file,
        "--loglevel", "INFO"
    ]
    
    # Adicionar classes específicas se necessário
    if enabled_scenarios:
        cmd.extend(enabled_scenarios)
    
    print(f"🔧 Comando: {' '.join(cmd)}")
    print("\n⏳ Executando teste...")
    
    try:
        # Executar comando
        result = subprocess.run(cmd, capture_output=False, text=True)
        
        if result.returncode == 0:
            print(f"\n✅ Teste concluído com sucesso!")
            print(f"📊 Relatório HTML: {report_file}")
            print(f"📈 Dados CSV: {csv_file}_*.csv")
        else:
            print(f"\n❌ Teste falhou com código: {result.returncode}")
            
        return result.returncode == 0
        
    except KeyboardInterrupt:
        print("\n⏹️  Teste interrompido pelo usuário")
        return False
    except Exception as e:
        print(f"\n❌ Erro ao executar teste: {e}")
        return False

def print_usage():
    """Mostra instruções de uso"""
    print("""
🚀 Script de Teste de Carga Headless

USAGE:
    python run_headless.py [config_file]

EXEMPLOS:
    python run_headless.py                    # Usa config_scenarios.json
    python run_headless.py my_config.json     # Usa arquivo personalizado

CONFIGURAÇÃO:
    Edite o arquivo config_scenarios.json para:
    - Definir host da API
    - Configurar número de usuários por cenário
    - Habilitar/desabilitar cenários
    - Ajustar tempo de execução

CENÁRIOS DISPONÍVEIS:
    • transacao    - Transação + Confirmação
    • desfazimento - Transação + Desfazimento  
    • cancelamento - Transação + Confirmação + Cancelamento
    """)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] in ["-h", "--help", "help"]:
            print_usage()
            sys.exit(0)
        config_file = sys.argv[1]
    else:
        config_file = "config_scenarios.json"
    
    success = run_headless_test(config_file)
    sys.exit(0 if success else 1)