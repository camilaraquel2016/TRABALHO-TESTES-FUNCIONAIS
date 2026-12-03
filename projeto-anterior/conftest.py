"""
Configuração compartilhada do pytest (fixtures) - testes do AutoPeças.

Antes de rodar, o AutoPeças precisa estar ligado (docker compose up -d).

Variáveis de ambiente opcionais:
    BASE_URL  -> endereço das telas (padrão http://localhost:8080)
    API_URL   -> endereço da API (padrão http://localhost:3000/api)
    HEADLESS  -> "1" para rodar sem abrir a janela do navegador

Opção --execucao N: guarda os prints das falhas em ../resultados/projeto-anterior/evidencias_execucao_N
(sem ela, os prints vão para a pasta evidencias). Ex.:
    python -m pytest -v -rs --execucao 1 --html=../resultados/projeto-anterior/execucao_1.html --self-contained-html
"""
import os
import pathlib

import pytest
from selenium import webdriver

BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")


def pytest_addoption(parser):
    parser.addoption("--execucao", default=None, help="número da execução (1, 2 ou 3)")


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.fixture
def driver(request):
    opcoes = webdriver.ChromeOptions()
    if os.getenv("HEADLESS") == "1":
        opcoes.add_argument("--headless=new")
    opcoes.add_argument("--window-size=1280,900")

    # Desliga o gerenciador de senhas do Chrome e o aviso de "senha vazada",
    # que aparece por cima da página e atrapalha os cliques do robô.
    opcoes.add_argument("--incognito")
    opcoes.add_argument("--disable-features=PasswordLeakDetection,PasswordManagerOnboarding")
    opcoes.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })

    drv = webdriver.Chrome(options=opcoes)
    drv.implicitly_wait(0)  # usamos esperas EXPLÍCITAS (WebDriverWait)
    yield drv
    # Se o teste falhou, salva um print da tela como evidência
    rep = getattr(request.node, "rep_call", None)
    if rep is not None and rep.failed:
        execucao = request.config.getoption("--execucao")
        if execucao:
            pasta = pathlib.Path(__file__).parent.parent / "resultados" / "projeto-anterior" / f"evidencias_execucao_{execucao}"
        else:
            pasta = pathlib.Path("evidencias")
        pasta.mkdir(parents=True, exist_ok=True)
        drv.save_screenshot(str(pasta / f"{request.node.name}_tela_final.png"))
        # print tirado no momento em que a última mensagem (pop-up) apareceu
        print_da_mensagem = getattr(drv, "print_da_mensagem", None)
        if print_da_mensagem:
            (pasta / f"{request.node.name}_mensagem.png").write_bytes(print_da_mensagem)
    drv.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Guarda o resultado de cada fase do teste para a fixture 'driver' consultar."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)