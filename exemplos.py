#!/usr/bin/env python3
"""
🚀 EXEMPLOS DE USO - Sistema de Teste de Carga

Execute este arquivo para ver exemplos práticos de como usar o sistema.
"""

def mostrar_exemplos():
    """Exibe exemplos de comandos para diferentes cenários de teste"""
    
    print("="*60)
    print("🚀 SISTEMA DE TESTE DE CARGA - EXEMPLOS DE USO")
    print("="*60)
    
    print("\n📦 1. INSTALAÇÃO")
    print("-"*40)
    print("py -m pip install -r requirements.txt")
    
    print("\n🎮 2. EXECUÇÃO BÁSICA")
    print("-"*40)
    print("# Execução automática (RECOMENDADO)")
    print("py run_headless.py")
    print("\n# Interface web")
    print("py -m locust --host https://k8s-hml.acquirer.fitbank.com.br")
    print("# Depois acesse: http://localhost:8089")
    
    print("\n🎯 3. CENÁRIOS INDIVIDUAIS")
    print("-"*40)
    print("# Apenas Transação (Transação → Confirmação)")
    print("py -m locust --headless -u 1 -r 1 -t 30s --host https://k8s-hml.acquirer.fitbank.com.br Transacao")
    print("\n# Apenas Desfazimento (Transação → Desfazimento)")
    print("py -m locust --headless -u 1 -r 1 -t 30s --host https://k8s-hml.acquirer.fitbank.com.br Desfazimento")
    print("\n# Apenas Cancelamento (Transação → Confirmação → Cancelamento)")
    print("py -m locust --headless -u 1 -r 1 -t 30s --host https://k8s-hml.acquirer.fitbank.com.br Cancelamento")
    
    print("\n⚡ 4. TESTES DE PERFORMANCE")
    print("-"*40)
    print("# Teste leve - 5 usuários por 2 minutos")
    print("py -m locust --headless -u 5 -r 2 -t 2m --host https://k8s-hml.acquirer.fitbank.com.br")
    print("\n# Teste médio - 20 usuários por 10 minutos")
    print("py -m locust --headless -u 20 -r 5 -t 10m --host https://k8s-hml.acquirer.fitbank.com.br")
    print("\n# Teste pesado - 50 usuários por 30 minutos")
    print("py -m locust --headless -u 50 -r 10 -t 30m --host https://k8s-hml.acquirer.fitbank.com.br")
    
    print("\n📊 5. COM RELATÓRIOS DETALHADOS")
    print("-"*40)
    print("# Gerar relatório HTML completo")
    print("py -m locust --headless -u 10 -r 2 -t 5m \\")
    print("  --host https://k8s-hml.acquirer.fitbank.com.br \\")
    print("  --html reports/meu_teste.html \\")
    print("  --csv reports/dados_csv")
    
    print("\n📋 6. VERIFICAR RESULTADOS")
    print("-"*40)
    print("# Log funcional diário")
    print("type logs\\execucoes_$(Get-Date -Format 'yyyyMMdd').log")
    print("\n# Arquivos gerados")
    print("dir gerados\\")
    print("dir responses\\")
    print("\n# Relatórios HTML")
    print("dir reports\\*.html")
    
    print("\n🔧 7. CONFIGURAÇÃO PERSONALIZADA")
    print("-"*40)
    print("# Editar config_scenarios.json para:")
    print("# - Habilitar/desabilitar cenários")  
    print("# - Ajustar número de usuários")
    print("# - Modificar tempo de execução")
    
    print("\n📁 8. ESTRUTURA DE ARQUIVOS GERADOS")
    print("-"*40)
    print("logs/execucoes_20250929.log           # 📋 Log funcional")
    print("gerados/20250929_120100_user1_*.json # 📤 Payloads enviados")
    print("responses/20250929_120105_user1_*.json # 📥 Respostas recebidas")
    print("reports/report_20250929_120100.html  # 📊 Relatório HTML")
    
    print("\n" + "="*60)
    print("🎯 COMECE COM: py run_headless.py")
    print("✅ Sistema pronto para uso!")
    print("="*60)

if __name__ == "__main__":
    mostrar_exemplos()