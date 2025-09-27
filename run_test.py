#!/usr/bin/env python3
"""
Script para executar testes de carga com diferentes configurações pré-definidas.
Exemplos de uso:
  py run_test.py --quick          # Teste rápido (5 users, 1min)
  py run_test.py --normal         # Teste normal (20 users, 5min)
  py run_test.py --stress         # Teste de stress (50 users, 10min)
  py run_test.py --custom -u 30 -t 3m  # Teste customizado
"""

import argparse
import subprocess
import sys
import os
from datetime import datetime

def run_locust_test(users, spawn_rate, run_time, host, headless=True, html_report=True):
    """Executa teste Locust com parâmetros especificados"""
    
    # Preparar comando base
    cmd = [sys.executable, "-m", "locust"]
    
    if headless:
        cmd.append("--headless")
    
    # Adicionar parâmetros
    cmd.extend([
        "-u", str(users),
        "-r", str(spawn_rate), 
        "-t", run_time,
        "--host", host
    ])
    
    # Gerar relatório HTML se solicitado
    if html_report and headless:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"reports/report_{timestamp}.html"
        cmd.extend(["--html", report_file])
        print(f"📈 Relatório será salvo em: {report_file}")
    
    print(f"🚀 Iniciando teste: {users} usuários, {spawn_rate}/s spawn rate, {run_time}")
    print(f"Command: {' '.join(cmd)}")
    
    # Criar diretório reports se não existir
    os.makedirs("reports", exist_ok=True)
    
    try:
        # Executar comando
        result = subprocess.run(cmd, check=True)
        print("✅ Teste concluído com sucesso!")
        return result.returncode
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao executar teste: {e}")
        return e.returncode
    except KeyboardInterrupt:
        print("⚠️ Teste interrompido pelo usuário")
        return 1

def main():
    parser = argparse.ArgumentParser(description="Executar testes de carga com Locust")
    
    # Configurações pré-definidas
    presets = parser.add_mutually_exclusive_group()
    presets.add_argument("--quick", action="store_true", help="Teste rápido (5 users, 1min)")
    presets.add_argument("--normal", action="store_true", help="Teste normal (20 users, 5min)")
    presets.add_argument("--stress", action="store_true", help="Teste de stress (50 users, 10min)")
    presets.add_argument("--load", action="store_true", help="Teste de carga (100 users, 15min)")
    
    # Parâmetros customizados
    parser.add_argument("-u", "--users", type=int, help="Número de usuários simultâneos")
    parser.add_argument("-r", "--spawn-rate", type=int, help="Taxa de spawn (users/segundo)")
    parser.add_argument("-t", "--run-time", type=str, help="Tempo de execução (ex: 5m, 300s)")
    parser.add_argument("--host", type=str, default="https://k8s-hml.acquirer.fitbank.com.br", help="URL da API")
    parser.add_argument("--no-headless", action="store_true", help="Executar com interface web")
    parser.add_argument("--no-report", action="store_true", help="Não gerar relatório HTML")
    
    args = parser.parse_args()
    
    # Definir parâmetros com base no preset ou argumentos
    if args.quick:
        users, spawn_rate, run_time = 5, 1, "1m"
        print("🏃 Modo Rápido selecionado")
    elif args.normal:
        users, spawn_rate, run_time = 20, 2, "5m"
        print("🚚 Modo Normal selecionado")
    elif args.stress:
        users, spawn_rate, run_time = 50, 5, "10m"
        print("💥 Modo Stress selecionado")
    elif args.load:
        users, spawn_rate, run_time = 100, 5, "15m"
        print("🏗️ Modo Carga selecionado")
    else:
        # Usar parâmetros customizados
        users = args.users or 10
        spawn_rate = args.spawn_rate or 2
        run_time = args.run_time or "2m"
        print("⚙️ Modo Customizado selecionado")
    
    # Executar teste
    return run_locust_test(
        users=users,
        spawn_rate=spawn_rate,
        run_time=run_time,
        host=args.host,
        headless=not args.no_headless,
        html_report=not args.no_report
    )

if __name__ == "__main__":
    sys.exit(main())
