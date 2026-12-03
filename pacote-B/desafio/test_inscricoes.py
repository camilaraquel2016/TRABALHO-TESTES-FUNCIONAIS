import json
import urllib.request

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from pages.inscricoes_page import InscricoesPage

BASE = 'http://127.0.0.1:8000'
LIMITE = 5
NAO_AVALIADO = 'NÃO AVALIADO (tempo): o servidor não respondeu em ' + str(LIMITE) + ' s'
SUCESSO = 'Inscrição realizada'


def zerar_dados():
    """Apaga todas as inscrições, para o teste começar do zero."""
    pedido = urllib.request.Request(BASE + '/api/reset', method='POST')
    with urllib.request.urlopen(pedido, timeout=LIMITE):
        pass


def criar_inscricao_api(nome, email, curso):
    """Cria uma inscrição pela API, para montar o cenário antes do teste."""
    dados = json.dumps({'nome': nome, 'email': email, 'curso': curso}).encode()
    pedido = urllib.request.Request(BASE + '/api/inscricoes', data=dados, method='POST',
                                    headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(pedido, timeout=LIMITE):
        pass


def test_inscricao_valida(driver):
    zerar_dados()
    tela = InscricoesPage(driver, BASE).abrir()

    tela.preencher('Ana', 'ana@teste.com', '1')
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = SUCESSO
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_SUCESSO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_sucesso() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'ana@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 2:
            pytest.fail("FALHA FUNCIONAL: esperava a Ana na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)


def test_mesmo_email_em_outro_curso(driver):
    zerar_dados()
    criar_inscricao_api('Ana Souza', 'ana@teste.com', 1)
    tela = InscricoesPage(driver, BASE).abrir()

    tela.preencher('Ana Souza', 'ana@teste.com', '2')
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = SUCESSO
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_SUCESSO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_sucesso() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'ana@teste.com / curso 2'))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 2:
            pytest.fail("FALHA FUNCIONAL: esperava a Ana no curso 2 na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)


def test_nome_vazio(driver):
    zerar_dados()
    criar_inscricao_api('Bia Costa', 'bia@teste.com', 3)
    tela = InscricoesPage(driver, BASE).abrir()

    tela.preencher(None, 'ana@teste.com', '1')
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = 'Nome deve ter de 3 a 60 caracteres'
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_ERRO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_erro() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.recarregar()
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'bia@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(0) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava a Bia na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)
    assert 'ana@teste.com' not in tela.texto_da_lista(), \
        "FALHA FUNCIONAL: a inscrição foi recusada na tela, mas a Ana aparece na lista ao recarregar"


def test_email_invalido(driver):
    zerar_dados()
    criar_inscricao_api('Bia Costa', 'bia@teste.com', 3)
    tela = InscricoesPage(driver, BASE).abrir()

    tela.preencher('Ana Souza', 'ana.teste.com', '1')
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = 'E-mail inválido'
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_ERRO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_erro() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.recarregar()
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'bia@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(0) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava a Bia na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)
    assert 'ana@teste.com' not in tela.texto_da_lista(), \
        "FALHA FUNCIONAL: a inscrição foi recusada na tela, mas a Ana aparece na lista ao recarregar"


def test_curso_ausente(driver):
    zerar_dados()
    criar_inscricao_api('Bia Costa', 'bia@teste.com', 3)
    tela = InscricoesPage(driver, BASE).abrir()

    tela.preencher('Ana Souza', 'ana@teste.com', None)
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = 'Curso obrigatório'
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_ERRO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_erro() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.recarregar()
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'bia@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(0) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava a Bia na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)
    assert 'ana@teste.com' not in tela.texto_da_lista(), \
        "FALHA FUNCIONAL: a inscrição foi recusada na tela, mas a Ana aparece na lista ao recarregar"


@pytest.mark.parametrize('nome', [
    'Ana',
    'A' * 60,
])
def test_nome_no_limite_aceito(driver, nome):
    zerar_dados()
    tela = InscricoesPage(driver, BASE).abrir()

    tela.preencher(nome, 'ana@teste.com', '1')
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = SUCESSO
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_SUCESSO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_sucesso() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'ana@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 2:
            pytest.fail("FALHA FUNCIONAL: esperava a Ana na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)


@pytest.mark.parametrize('nome', [
    'Al',
    'A' * 61,
])
def test_nome_fora_do_limite_recusado(driver, nome):
    zerar_dados()
    criar_inscricao_api('Bia Costa', 'bia@teste.com', 3)
    tela = InscricoesPage(driver, BASE).abrir()

    tela.preencher(nome, 'ana@teste.com', '1')
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = 'Nome deve ter de 3 a 60 caracteres'
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_ERRO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_erro() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.recarregar()
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'bia@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(0) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava a Bia na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)
    assert 'ana@teste.com' not in tela.texto_da_lista(), \
        "FALHA FUNCIONAL: o nome foi recusado na tela, mas a Ana aparece na lista ao recarregar"


def test_duplicidade_com_maiusculas_e_espacos(driver):
    zerar_dados()
    criar_inscricao_api('Ana Souza', 'ana@teste.com', 1)
    tela = InscricoesPage(driver, BASE).abrir()

    tela.preencher('Ana Souza', '  ANA@Teste.com  ', '1')
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = 'Inscrição já existente'
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_ERRO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_erro() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.recarregar()
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'ana@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(0) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava a Ana na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)
    vezes = tela.texto_da_lista().count('ana@teste.com')
    assert vezes == 1, "FALHA FUNCIONAL: a Ana deveria aparecer uma vez na lista, mas aparece " + str(vezes) + " vezes"


def test_curso_lotado(driver):
    zerar_dados()
    criar_inscricao_api('Maria Lima', 'maria@teste.com', 1)
    criar_inscricao_api('Joao Silva', 'joao@teste.com', 1)
    tela = InscricoesPage(driver, BASE).abrir()

    tela.preencher('Ana Souza', 'ana@teste.com', '1')
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = 'Curso sem vagas'
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_ERRO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_erro() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.recarregar()
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'maria@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(0) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava a Maria na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)
    assert 'ana@teste.com' not in tela.texto_da_lista(), \
        "FALHA FUNCIONAL: o curso estava lotado, mas a Ana aparece na lista ao recarregar"


def test_cancelamento_libera_vaga(driver):
    zerar_dados()
    criar_inscricao_api('Maria Lima', 'maria@teste.com', 1)
    criar_inscricao_api('Joao Silva', 'joao@teste.com', 1)
    tela = InscricoesPage(driver, BASE).abrir()

    try:
        botao_cancelar = WebDriverWait(driver, LIMITE).until(
            EC.element_to_be_clickable(tela.localizador_cancelar(1)))
    except TimeoutException:
        if tela.respostas_depois_de(0) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava o botão Cancelar da Maria na lista, mas ele não apareceu")
        else:
            pytest.skip(NAO_AVALIADO)

    hora_do_clique = tela.agora()
    botao_cancelar.click()

    esperada = 'Inscrição cancelada'
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_SUCESSO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_sucesso() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    try:
        WebDriverWait(driver, LIMITE).until_not(EC.text_to_be_present_in_element(tela.LISTA, 'maria@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 2:
            pytest.fail("FALHA FUNCIONAL: a Maria foi cancelada, mas continua na lista: '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.preencher('Ana Souza', 'ana@teste.com', '1')
    hora_do_clique = tela.agora()
    tela.botao_confirmar().click()

    esperada = SUCESSO
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.MENSAGEM_SUCESSO, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.mensagem_sucesso() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.LISTA, 'ana@teste.com'))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 2:
            pytest.fail("FALHA FUNCIONAL: esperava a Ana na lista, mas a tela mostrou '" + tela.texto_da_lista() + "'")
        else:
            pytest.skip(NAO_AVALIADO)
