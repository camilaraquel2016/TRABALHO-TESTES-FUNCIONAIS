"""
Configuração compartilhada do pytest (fixtures).

O Selenium 4.6+ já baixa o driver correto sozinho (Selenium Manager):
não é preciso instalar o chromedriver manualmente.

Variáveis de ambiente opcionais:
    BASE_URL  -> endereço do sistema (padrão http://localhost:5000)
    HEADLESS  -> "1" para rodar sem abrir a janela do navegador
    CI        -> "1" ao rodar em contêiner/pipeline (desliga o sandbox do Chrome)
    CHROMEDRIVER -> caminho de um chromedriver.exe, para não usar o Selenium Manager
"""
import os
import pathlib

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.fixture
def driver(request):
    opcoes = webdriver.ChromeOptions()
    if os.getenv("HEADLESS") == "1":
        opcoes.add_argument("--headless=new")
    if os.getenv("CI") == "1":  # contêiner / GitHub Actions
        opcoes.add_argument("--no-sandbox")
        opcoes.add_argument("--disable-dev-shm-usage")
    opcoes.add_argument("--window-size=1280,900")

    # Desliga o gerenciador de senhas do Chrome e o aviso de "senha vazada",
    # que aparece por cima da página depois do login e atrapalha os cliques do robô.
    opcoes.add_argument("--incognito")
    opcoes.add_argument("--disable-features=PasswordLeakDetection,PasswordManagerOnboarding")
    opcoes.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })

    # Se CHROMEDRIVER tiver o caminho de um chromedriver.exe, usamos ele direto.
    # Serve para quando o Windows bloqueia o selenium-manager.exe.
    caminho_driver = os.getenv("CHROMEDRIVER")
    if caminho_driver:
        drv = webdriver.Chrome(options=opcoes, service=Service(caminho_driver))
    else:
        drv = webdriver.Chrome(options=opcoes)
    drv.implicitly_wait(0)  # usamos esperas EXPLÍCITAS (WebDriverWait)
    yield drv
    # Se o teste falhou, salva um print da tela como evidência
    rep = getattr(request.node, "rep_call", None)
    if rep is not None and rep.failed:
        pasta = pathlib.Path("evidencias")
        pasta.mkdir(exist_ok=True)
        drv.save_screenshot(str(pasta / f"{request.node.name}.png"))
    drv.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Guarda o resultado de cada fase do teste para a fixture 'driver' consultar."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)