# 🚀 Projeto de Teste de Carga - APIs Financeiras

Projeto Locust para testes de carga das APIs de transações financeiras (transação, cancelamento, desfazimento e confirmação).

## 📋 Funcionalidades

- ✅ **Transações Completas**: Transação + Confirmação
- ✅ **Cancelamentos**: Transação + Confirmação + Cancelamento  
- ✅ **Desfazimentos**: Transação + Desfazimento direto
- ✅ **Geração de Dados**: NSU, valores, datas e nomes automáticos
- ✅ **Relatórios**: Métricas detalhadas de performance
- ✅ **Logs Detalhados**: Acompanhamento em tempo real

## 🏗️ Estrutura do Projeto

```
carga/
├── locustfile.py           # Cenários de teste principal
├── config.py               # Configurações do projeto
├── requirements.txt        # Dependências Python
├── README.md              # Esta documentação
├── utils/                 # Utilitários
│   ├── api_caller.py      # Chamadas para APIs
│   ├── json_handler.py    # Manipulação de payloads
│   └── generators.py      # Geração de dados aleatórios
├── defaults/              # Templates JSON
│   ├── payload_default_transacao.json
│   ├── payload_default_cancelamento.json
│   ├── payload_default_desfazimento.json
│   └── payload_default_confirmacao.json
├── gerados/               # Payloads gerados (criado automaticamente)
├── responses/             # Respostas das APIs (criado automaticamente)
└── reports/               # Logs e relatórios (criado automaticamente)
```

## 🚀 Como Usar

### 1. Instalar Dependências

```powershell
# Navegar para a pasta do projeto
cd C:\Users\Tiago\Desktop\carga

# Instalar dependências
py -m pip install -r requirements.txt
```

### 2. Executar Testes de Carga

#### Interface Web (Recomendado)
```powershell
# Iniciar Locust com interface web
py -m locust

# Abrir http://localhost:8089 no navegador
# Configurar:
# - Número de usuários: 10-50 (comece pequeno)
# - Spawn rate: 2-5 usuários/segundo
# - Host: https://k8s-hml.acquirer.fitbank.com.br
```

#### Linha de Comando (Headless)
```powershell
# Teste rápido: 10 usuários por 2 minutos
py -m locust --headless -u 10 -r 2 -t 2m --host=https://k8s-hml.acquirer.fitbank.com.br

# Teste longo: 50 usuários por 10 minutos
py -m locust --headless -u 50 -r 5 -t 10m --host=https://k8s-hml.acquirer.fitbank.com.br

# Com relatório HTML
py -m locust --headless -u 20 -r 2 -t 5m --host=https://k8s-hml.acquirer.fitbank.com.br --html reports/report.html
```

## 📊 Cenários de Teste

O projeto oferece **3 classes de usuário separadas** para controle individual:

| Cenário | Classe | Descrição |
|---------|--------|----------|
| **Transação + Confirmação** | `TransacaoConfirmacaoUser` | Fluxo básico: Transação → Confirmação |
| **Transação + Desfazimento** | `TransacaoDesfazimentoUser` | Fluxo de desfazimento: Transação → Desfazimento |
| **Transação + Confirmação + Cancelamento** | `TransacaoConfirmacaoCancelamentoUser` | Fluxo completo: Transação → Confirmação → Cancelamento |

### 🎛️ Seletor de Cenários

Use o comando com `--class-picker` para escolher quais cenários executar:

```powershell
py -m locust --class-picker --web-port 8090
```

Na interface web você pode:
- ✅ Marcar/desmarcar cenários específicos
- ⚙️ Distribuir usuários entre cenários selecionados
- 📊 Ver estatísticas separadas por cenário

## 🎯 Métricas Monitoradas

- **RPS** (Requests Per Second)
- **Tempo de Resposta** (min/med/max/p95/p99)
- **Taxa de Erro** (%)
- **Throughput** (dados/segundo)
- **Usuários Simultâneos**

## ⚙️ Configurações Avançadas

### Variáveis de Ambiente

```powershell
# Configurar número de usuários padrão
$env:LOCUST_USERS = "20"

# Configurar taxa de spawn
$env:LOCUST_SPAWN_RATE = "3"

# Configurar tempo de execução
$env:LOCUST_RUN_TIME = "10m"

# Configurar URL da API
$env:API_BASE_URL = "https://k8s-hml.acquirer.fitbank.com.br"
```

### Personalizar Cenários

Edite o arquivo `locustfile.py` para:
- Alterar pesos dos cenários (decorador `@task(peso)`)
- Modificar tempo de espera entre requisições
- Adicionar novos cenários de teste
- Customizar validações

## 📈 Interpretando Resultados

### ✅ **Bons Indicadores**
- Taxa de erro < 1%
- P95 < 2000ms
- RPS estável durante o teste
- Sem timeouts

### ⚠️ **Sinais de Alerta**
- Taxa de erro > 5%
- P95 > 5000ms
- RPS declinante
- Muitos timeouts (HTTP 504)

### 🔴 **Problemas Críticos**
- Taxa de erro > 10%
- Tempo de resposta crescente
- APIs retornando HTTP 5xx
- Falhas de conexão

## 🐛 Troubleshooting

### Erro: "Import locust could not be resolved"
```powershell
# Instalar Locust
py -m pip install locust
```

### Erro: "Connection refused"
```powershell
# Verificar se a API está acessível
curl https://k8s-hml.acquirer.fitbank.com.br/capture-terminal/api/v1/transactions/
```

### Performance baixa
- Reduzir número de usuários simultâneos
- Aumentar tempo de espera entre requisições
- Verificar logs em `reports/locust_test.log`

## 📞 Suporte

Para dúvidas sobre:
- **Configuração**: Verifique `config.py`
- **Logs**: Consulte `reports/locust_test.log`
- **Payloads**: Confira pasta `defaults/`
- **Resultados**: Analise relatórios em `reports/`

---

**🎯 Objetivo**: Simular carga real de usuários e identificar limites de performance das APIs financeiras.
