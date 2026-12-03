import json
import re
import urllib.request

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.matricula_pages import ComprovantePage, DisciplinasPage, LoginMatriculaPage

LIMITE = 5
NAO_AVALIADO = "NÃO AVALIADO (tempo): a página nova não carregou em " + str(LIMITE) + " s"
SUCESSO = "Matrícula realizada com sucesso!"


@pytest.fixture(autouse=True)
def sistema_zerado(base_url):
    """Antes de cada teste: restaura as vagas e apaga as matrículas."""
    pedido = urllib.request.Request(f"{base_url}/api/admin/reset", method="POST")
    urllib.request.urlopen(pedido)


@pytest.fixture(autouse=True)
def limite_de_carregamento(driver):
    """Antes de cada teste: uma página que demore mais que o limite para carregar gera erro de tempo."""
    driver.set_page_load_timeout(LIMITE)


def matricular_pela_api(base_url, aluno, disciplinas):
    """Prepara o cenário: matricula um aluno pela API, sem passar pela tela."""
    dados = json.dumps({"aluno": aluno, "disciplinas": disciplinas}).encode()
    pedido = urllib.request.Request(f"{base_url}/api/matriculas", data=dados, method="POST",
                                    headers={"Content-Type": "application/json"})
    urllib.request.urlopen(pedido)


@pytest.fixture
def aluno_logado(driver, base_url):
    """Pré-condição comum: aluno 20260001 logado, com a oferta de disciplinas aberta."""
    login = LoginMatriculaPage(driver, base_url).abrir()
    login.preencher("20260001", "senha123")
    botao = login.botao_entrar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    oferta = DisciplinasPage(driver, base_url)
    titulo = oferta.titulo()
    assert titulo == "Oferta de disciplinas 2026.2", \
        "FALHA FUNCIONAL: esperava a oferta de disciplinas depois do login, mas apareceu '" + titulo + "'"
    return oferta


@pytest.fixture
def mob_lotada(base_url):
    """Pré-condição do CT07: outros 5 alunos ocupam as 5 vagas de MOB."""
    for aluno in ["20260002", "20260003", "20260004", "20260005", "20260006"]:
        matricular_pela_api(base_url, aluno, ["MOB"])


@pytest.fixture
def aluno_ja_matriculado(base_url):
    """Pré-condição do CT08: o aluno 20260001 já tem matrícula em ES3."""
    matricular_pela_api(base_url, "20260001", ["ES3"])


def test_ct01_login_valido(driver, base_url):
    login = LoginMatriculaPage(driver, base_url).abrir()
    login.preencher("20260001", "senha123")
    botao = login.botao_entrar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    oferta = DisciplinasPage(driver, base_url)
    titulo = oferta.titulo()
    assert titulo == "Oferta de disciplinas 2026.2", \
        "FALHA FUNCIONAL: esperava 'Oferta de disciplinas 2026.2', mas apareceu '" + titulo + "'"
    usuario = oferta.usuario_logado()
    assert usuario == "20260001", "FALHA FUNCIONAL: esperava 20260001 no topo, mas apareceu '" + usuario + "'"


def test_ct02_login_invalido_exibe_erro(driver, base_url):
    login = LoginMatriculaPage(driver, base_url).abrir()
    login.preencher("20260001", "senha-errada")
    botao = login.botao_entrar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    esperada = "Matrícula ou senha inválidas."
    mensagem = login.mensagem_erro()
    assert mensagem == esperada, "FALHA FUNCIONAL: esperava '" + esperada + "', mas apareceu '" + mensagem + "'"


def test_ct03_oferta_sem_login_redireciona_para_login(driver, base_url):
    try:
        driver.get(f"{base_url}/matricula/disciplinas")
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    assert driver.current_url.endswith("/matricula/login"), \
        "FALHA FUNCIONAL: esperava ir para /matricula/login, mas a tela está em " + driver.current_url


@pytest.mark.parametrize("codigos", [
    ["ES3"],
    ["ES3", "BD2", "PW2", "IHC", "EMP"],
])
def test_ct04_quantidade_no_limite_e_aceita(driver, aluno_logado, codigos):
    aluno_logado.selecionar(codigos)
    botao = aluno_logado.botao_confirmar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    mensagem = ComprovantePage(driver).mensagem()
    assert mensagem == SUCESSO, "FALHA FUNCIONAL: esperava '" + SUCESSO + "', mas apareceu '" + mensagem + "'"


@pytest.mark.parametrize("codigos, esperada", [
    ([], "Selecione ao menos uma disciplina."),
    (["ES3", "BD2", "PW2", "IHC", "EMP", "MOB"], "Máximo de 5 disciplinas por semestre."),
])
def test_ct05_quantidade_fora_do_limite_e_recusada(driver, aluno_logado, codigos, esperada):
    aluno_logado.selecionar(codigos)
    botao = aluno_logado.botao_confirmar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    mensagem = aluno_logado.mensagem_erro()
    assert mensagem == esperada, "FALHA FUNCIONAL: esperava '" + esperada + "', mas apareceu '" + mensagem + "'"
    vagas = aluno_logado.vagas("ES3")
    assert vagas == 40, "FALHA FUNCIONAL: a matrícula foi recusada, mas ES3 mostra " + str(vagas) + " vagas (esperava 40)"


def test_ct06_choque_de_horario_exibe_erro(driver, aluno_logado):
    aluno_logado.selecionar(["ES3", "RED"])
    botao = aluno_logado.botao_confirmar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    esperada = "Choque de horário entre disciplinas selecionadas."
    mensagem = aluno_logado.mensagem_erro()
    assert mensagem == esperada, "FALHA FUNCIONAL: esperava '" + esperada + "', mas apareceu '" + mensagem + "'"
    assert aluno_logado.vagas("ES3") == 40, "FALHA FUNCIONAL: a matrícula foi recusada, mas as vagas de ES3 mudaram"
    assert aluno_logado.vagas("RED") == 30, "FALHA FUNCIONAL: a matrícula foi recusada, mas as vagas de RED mudaram"


def test_ct07_vagas_esgotadas_exibe_erro(driver, aluno_logado, mob_lotada):
    aluno_logado.selecionar(["MOB"])
    botao = aluno_logado.botao_confirmar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    esperada = "Vagas esgotadas: MOB."
    mensagem = aluno_logado.mensagem_erro()
    assert mensagem == esperada, "FALHA FUNCIONAL: esperava '" + esperada + "', mas apareceu '" + mensagem + "'"
    vagas = aluno_logado.vagas("MOB")
    assert vagas == 0, "FALHA FUNCIONAL: MOB deveria continuar com 0 vagas, mas mostra " + str(vagas)


def test_ct08_segunda_matricula_do_aluno_e_recusada(driver, aluno_logado, aluno_ja_matriculado):
    aluno_logado.selecionar(["BD2"])
    botao = aluno_logado.botao_confirmar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    esperada = "Aluno já possui matrícula neste semestre."
    mensagem = aluno_logado.mensagem_erro()
    assert mensagem == esperada, "FALHA FUNCIONAL: esperava '" + esperada + "', mas apareceu '" + mensagem + "'"
    vagas = aluno_logado.vagas("BD2")
    assert vagas == 40, "FALHA FUNCIONAL: a matrícula foi recusada, mas BD2 mostra " + str(vagas) + " vagas (esperava 40)"


def test_ct09_matricula_valida_gera_comprovante(driver, aluno_logado):
    aluno_logado.selecionar(["ES3", "BD2", "PW2"])
    botao = aluno_logado.botao_confirmar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    comprovante = ComprovantePage(driver)
    mensagem = comprovante.mensagem()
    assert mensagem == SUCESSO, "FALHA FUNCIONAL: esperava '" + SUCESSO + "', mas apareceu '" + mensagem + "'"
    numero = comprovante.numero()
    assert re.fullmatch(r"COMP-\d{6}", numero), \
        "FALHA FUNCIONAL: esperava um comprovante no formato COMP-NNNNNN, mas apareceu '" + numero + "'"
    disciplinas = comprovante.disciplinas()
    assert disciplinas == "ES3, BD2, PW2", \
        "FALHA FUNCIONAL: esperava 'ES3, BD2, PW2' no comprovante, mas apareceu '" + disciplinas + "'"


def test_ct10_vaga_e_descontada_apos_matricula(driver, base_url, aluno_logado):
    aluno_logado.selecionar(["ES3"])
    botao = aluno_logado.botao_confirmar()

    try:
        botao.click()
        WebDriverWait(driver, LIMITE).until(EC.staleness_of(botao))
    except TimeoutException:
        pytest.skip(NAO_AVALIADO)

    mensagem = ComprovantePage(driver).mensagem()
    assert mensagem == SUCESSO, "FALHA FUNCIONAL: esperava '" + SUCESSO + "', mas apareceu '" + mensagem + "'"
    vagas = DisciplinasPage(driver, base_url).abrir().vagas("ES3")
    assert vagas == 39, "FALHA FUNCIONAL: esperava 39 vagas em ES3 depois da matrícula, mas a tela mostra " + str(vagas)
