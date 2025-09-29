# 🚀 Sistema de Teste de Carga - APIs Financeiras

Sistema completo de testes de carga para APIs de transações financeiras com **3 cenários independentes**: Transação, Desfazimento e Cancelamento.

## ⚡ Comandos Rápidos

### 🖥️ **Interface Web com Seletor de Cenários**
```powershell
py -m locust --class-picker
# Acesse: http://localhost:8089
```

### 🤖 **Execução Automática (Headless)**
```powershell
py run_headless.py
# Logs salvos em: logs/execucoes_YYYYMMDD.log
```

### ⚡ **Teste Rápido Individual**
```powershell
# Apenas 1 cenário por 30 segundos
py -m locust --headless -u 1 -r 1 -t 30s Transacao
py -m locust --headless -u 1 -r 1 -t 30s Desfazimento  
py -m locust --headless -u 1 -r 1 -t 30s Cancelamento
```

---

## ✨ Principais Funcionalidades

- 🎯 **3 Cenários Separados**: Transação, Desfazimento, Cancelamento
- 🔄 **Fluxos Completos**: Transação→Confirmação, Transação→Desfazimento, Transação→Confirmação→Cancelamento
- 📊 **Logs Diários**: Sistema de log funcional em `logs/execucoes_YYYYMMDD.log`
- 💾 **Arquivos Salvos**: Todos payloads e responses organizados por timestamp
- ⚙️ **Configuração JSON**: Controle via `config_scenarios.json`
- 🖥️ **Interface Web + Headless**: Duas formas de execução
- 📈 **Relatórios HTML**: Métricas detalhadas de performance

## 🏗️ Estrutura do Projeto

```
carga/
├── 📋 locustfile.py              # Cenários principais (3 classes independentes)
├── 🤖 run_headless.py            # Execução automática via JSON config
├── ⚙️ config_scenarios.json      # Configuração dinâmica dos cenários
├── 🔧 config.py                  # Configurações do sistema
├── 📦 requirements.txt           # Dependências do projeto
├── 📚 README.md                  # Esta documentação
├──  exemplos.py               # Guia prático de uso
├── utils/                       # Utilitários essenciais
│   ├── 📝 logger.py            # Sistema de log diário funcional
│   ├── 🔄 json_handler.py      # Manipulação inteligente de JSONs
│   └── 🎲 generators.py        # Geração de dados realistas
├── defaults/                    # Templates JSON validados
│   ├── payload_default_transacao.json     # Base para transações
│   ├── payload_default_confirmacao.json   # Base para confirmações
│   ├── payload_default_desfazimento.json  # Base para desfazimentos
│   └── payload_default_cancelamento.json  # Base para cancelamentos
├── logs/                        # 📋 Logs diários (execucoes_YYYYMMDD.log)
├── gerados/                     # � Payloads enviados (org. por timestamp)
├── responses/                   # 📥 Respostas recebidas (com status codes)
└── reports/                     # 📊 Relatórios HTML + CSV do Locust
```

## 🚀 Guia de Uso

### 1. 📦 Instalação

```powershell
# Clonar o repositório
git clone https://github.com/Bytigus1984/locust-carga.git
cd locust-carga

# Instalar dependências
py -m pip install -r requirements.txt
```

**📋 Requirements:**
```txt
locust==2.31.8          # Framework de teste de carga
requests==2.32.5        # Cliente HTTP para APIs
```

### 2. ⚙️ Configuração

Edite o arquivo `config_scenarios.json` para ajustar os cenários:

```json
{
  "test_config": {
    "total_users": 3,
    "spawn_rate": 1,
    "run_time": "60s"
  },
  "scenarios": {
    "transacao": {"enabled": true, "users": 1},
    "desfazimento": {"enabled": true, "users": 1}, 
    "cancelamento": {"enabled": true, "users": 1}
  }
}
```

### 3. 🎮 Execução

#### 🖥️ **Interface Web Interativa** (Recomendado)
```powershell
# Iniciar interface web com seletor de classes
py -m locust --class-picker
```

**🎯 Como usar a interface:**
1. **Abrir navegador**: Acesse http://localhost:8089
2. **Configurar teste**:
   - **Number of users**: Total de usuários simultâneos (ex: 3)
   - **Spawn rate**: Usuários por segundo (ex: 1)
   - **Host**: Configurado automaticamente (https://k8s-hml.acquirer.fitbank.com.br)
3. **Escolher cenários**: Marque as classes desejadas:
   - ☑️ `Transacao` - Para testes de transação + confirmação
   - ☑️ `Desfazimento` - Para testes de transação + desfazimento  
   - ☑️ `Cancelamento` - Para testes de transação + confirmação + cancelamento
4. **Iniciar teste**: Clique em "Start swarming"
5. **Monitorar**: Veja métricas em tempo real e pare quando necessário

**💡 Exemplos de configuração:**
- **Teste simples**: 3 users, 1 spawn rate, todas as classes
- **Teste individual**: 1 user, 1 spawn rate, apenas 1 classe
- **Teste de carga**: 10 users, 2 spawn rate, classes selecionadas

#### 🤖 **Modo Headless** (Automático)
```powershell
# Execução automática com configuração JSON
py run_headless.py

# Resultado: Logs em logs/execucoes_YYYYMMDD.log
```

#### ⚡ **Comandos Manuais**
```powershell
# Teste individual - Apenas Transação
py -m locust --headless -u 1 -r 1 -t 30s Transacao

# Teste individual - Apenas Desfazimento  
py -m locust --headless -u 1 -r 1 -t 30s Desfazimento

# Teste individual - Apenas Cancelamento
py -m locust --headless -u 1 -r 1 -t 30s Cancelamento

# Todos os cenários juntos
py -m locust --headless -u 3 -r 1 -t 60s Transacao Desfazimento Cancelamento
```

## 📊 Cenários Disponíveis

| Cenário | Fluxo | Arquivos Gerados | Descrição |
|---------|-------|------------------|-----------|
| **🔄 Transacao** | Transação → Confirmação | 4 arquivos | Fluxo padrão de pagamento |
| **↩️ Desfazimento** | Transação → Desfazimento | 4 arquivos | Estorno direto da transação |
| **❌ Cancelamento** | Transação → Confirmação → Cancelamento | 6 arquivos | Cancelamento pós-confirmação |

### 📁 **Arquivos Gerados por Execução**

**Cada cenário salva:**
- `📤 *_request.json` - Payload enviado para API
- `📥 *_response_XXX.json` - Resposta da API (XXX = status code)

**Exemplo de execução completa:**
```
logs/execucoes_20250929.log     # 📋 Log funcional
gerados/                        # 📤 7 payloads
  ├── 20250929_120100_user1_transacao_request.json
  ├── 20250929_120105_user1_confirmacao_request.json  
  ├── 20250929_120110_user2_transacao_request.json
  ├── 20250929_120115_user2_desfazimento_request.json
  ├── 20250929_120120_user3_transacao_request.json
  ├── 20250929_120125_user3_confirmacao_request.json
  └── 20250929_120130_user3_cancelamento_request.json
responses/                      # 📥 7 responses
  ├── 20250929_120105_user1_transacao_response_200.json
  ├── 20250929_120110_user1_confirmacao_response_200.json
  └── ... (todas as respostas)
```

## 📈 Logs e Relatórios

### 📋 **Log Diário Funcional** (`logs/execucoes_YYYYMMDD.log`)

```log
[12:45:04] [user_1070] [Transacao] [TRANSACAO] [⏳INICIANDO]
[12:45:08] [user_1070] [Transacao] [TRANSACAO] [✅SUCESSO] ID:01999626-21dd... Tempo:4161ms
[12:45:08] [user_1070] [Transacao] [CONFIRMACAO] [⏳INICIANDO] 
[12:45:09] [user_1070] [Transacao] [CONFIRMACAO] [✅SUCESSO] ID:01999626-21dd... Tempo:1035ms
[12:45:09] [user_1070] [Transacao] [RESUMO] [✅CONCLUÍDO] Total:2 Sucesso:2 Erros:0
```

### 📊 **Relatórios HTML** (`reports/report_YYYYMMDD_HHMMSS.html`)

- **RPS** (Requests Per Second)
- **Tempos de Resposta** (min/avg/max/p50/p95/p99)
- **Taxa de Erro** por endpoint
- **Gráficos de Performance** ao longo do tempo
- **Distribuição de usuários** por cenário

## ⚙️ Exemplos de Uso Avançado

### 🎯 **Testes de Performance**

```powershell
# Teste de stress - 50 usuários simultâneos
py -m locust --headless -u 50 -r 5 -t 10m

# Teste de carga prolongado - 2 horas
py -m locust --headless -u 20 -r 2 -t 2h

# Teste com relatórios detalhados
py -m locust --headless -u 10 -r 2 -t 5m --html reports/teste_performance.html --csv reports/dados_csv
```

### 🔧 **Personalização**

**Modificar timeout (config.py):**
```python
API_CONFIG = {
    "timeout": 30,  # 30 segundos
    # ...
}
```

**Ajustar cenários (config_scenarios.json):**
```json
{
  "scenarios": {
    "transacao": {"enabled": true, "users": 5},
    "desfazimento": {"enabled": false, "users": 0},
    "cancelamento": {"enabled": true, "users": 2}
  }
}
```

**Templates customizados (defaults/):**
- Edite os JSONs base para alterar dados padrão

## � Interpretando Resultados

### ✅ **Indicadores de Sucesso** 
```log
[12:45:09] [user_1070] [Transacao] [RESUMO] [✅CONCLUÍDO] Total:2 Sucesso:2 Erros:0
```
- Taxa de erro = 0%
- Todas as operações com status ✅SUCESSO
- Tempos de resposta < 5000ms
- IDs de transação gerados corretamente

### ⚠️ **Sinais de Alerta**
```log  
[12:45:09] [user_1070] [Transacao] [TRANSACAO] [❌ERRO] HTTP 400
```
- Taxa de erro > 5%  
- Tempos de resposta > 10000ms
- Erros HTTP 4xx (configuração)
- Timeouts frequentes

### 🔴 **Problemas Críticos**
- Taxa de erro > 50%
- Erros HTTP 5xx (servidor)
- Falhas de conexão
- Sistema não responsivo

## 🐛 Troubleshooting

### ❌ **Erro: "Campo BrandId inválido"**
```powershell
# Verificar config.py - usar brandId: 3, productId: 6
```

### ❌ **Erro: "Import locust could not be resolved"** 
```powershell
py -m pip install -r requirements.txt
```

### ❌ **Performance baixa**
```powershell
# Reduzir usuários simultâneos
# Editar config_scenarios.json:
"total_users": 1,  # Começar pequeno
"spawn_rate": 1    # 1 usuário/segundo
```

### ❌ **APIs não respondem**
```powershell
# Testar conectividade (host configurado automaticamente)
curl https://k8s-hml.acquirer.fitbank.com.br/capture-terminal/api/v1/transactions/
```

## 📞 Suporte e Recursos

### 📁 **Arquivos Importantes**
- `logs/execucoes_*.log` - **Log funcional diário**
- `config_scenarios.json` - **Configuração dos cenários**  
- `gerados/*.json` - **Payloads para debug**
- `responses/*.json` - **Respostas para análise**

### 🎯 **Casos de Uso**
- **Teste de Regressão**: 1 usuário por cenário 
- **Teste de Carga**: 10-50 usuários simultâneos
- **Teste de Stress**: 100+ usuários
- **Monitoramento**: Execução contínua headless

### 📈 **Próximos Passos**
1. Validar cenários com poucos usuários
2. Aumentar carga gradualmente  
3. Monitorar logs funcionais
4. Analisar tempos de resposta
5. Identificar gargalos

---

**🚀 Sistema pronto para uso! Comece com `py run_headless.py` para ver tudo funcionando.**
