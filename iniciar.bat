@echo off
:: 🚀 INICIALIZADOR DO SISTEMA DE TESTE DE CARGA
:: Execute este arquivo para configurar e iniciar o sistema

title Sistema de Teste de Carga - APIs Financeiras

echo.
echo ================================================================
echo 🚀 SISTEMA DE TESTE DE CARGA - APIS FINANCEIRAS
echo ================================================================
echo.

:: Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado! Instale Python 3.8+ primeiro.
    pause
    exit /b 1
)

:: Verificar se as dependências estão instaladas
python -c "import locust" >nul 2>&1
if errorlevel 1 (
    echo 📦 Instalando dependências...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Erro ao instalar dependências!
        pause
        exit /b 1
    )
    echo ✅ Dependências instaladas com sucesso!
    echo.
)

:: Menu de opções
:menu
echo.
echo Escolha uma opção:
echo.
echo 1. 🤖 Execução Automática (Headless) - RECOMENDADO
echo 2. 🖥️  Interface Web (localhost:8089)
echo 3. 📋 Ver Logs de Execução
echo 4. 📁 Abrir Pasta de Resultados
echo 5. 📊 Ver Exemplos de Uso
echo 6. ❌ Sair
echo.
set /p opcao="Digite sua opção (1-6): "

if "%opcao%"=="1" goto execucao_headless
if "%opcao%"=="2" goto interface_web
if "%opcao%"=="3" goto ver_logs
if "%opcao%"=="4" goto abrir_resultados
if "%opcao%"=="5" goto ver_exemplos
if "%opcao%"=="6" goto sair
goto menu

:execucao_headless
echo.
echo 🤖 Iniciando execução automática...
echo ✅ Logs serão salvos em: logs\execucoes_%date:~6,4%%date:~3,2%%date:~0,2%.log
echo ⚠️  Pressione Ctrl+C para parar
echo.
python run_headless.py
echo.
echo ✅ Execução concluída! 
echo 📋 Verifique os logs e arquivos gerados.
pause
goto menu

:interface_web
echo.
echo 🖥️  Iniciando interface web...
echo 🌐 Acesse: http://localhost:8089 
echo ⚠️  Pressione Ctrl+C para parar
echo.
echo Host sugerido: https://k8s-hml.acquirer.fitbank.com.br
echo Usuários sugeridos: 1-10 (comece pequeno)
echo.
python -m locust --host https://k8s-hml.acquirer.fitbank.com.br
pause
goto menu

:ver_logs
echo.
echo 📋 LOGS DE EXECUÇÃO:
echo.
if exist logs\execucoes_*.log (
    for %%f in (logs\execucoes_*.log) do (
        echo 📄 %%f
        type "%%f" | more
        echo.
    )
) else (
    echo ⚠️  Nenhum log encontrado. Execute um teste primeiro.
)
pause
goto menu

:abrir_resultados
echo.
echo 📁 Abrindo pasta de resultados...
start .
echo ✅ Pastas importantes:
echo    📋 logs\ - Logs funcionais diários
echo    📤 gerados\ - Payloads enviados
echo    📥 responses\ - Respostas das APIs  
echo    📊 reports\ - Relatórios HTML
pause
goto menu

:ver_exemplos
echo.
python exemplos.py
pause
goto menu

:sair
echo.
echo 👋 Obrigado por usar o Sistema de Teste de Carga!
echo 📚 Documentação completa: README.md
echo 🐛 Suporte: https://github.com/Bytigus1984/locust-carga
echo.
pause
exit /b 0