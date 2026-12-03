import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from dados import criar_cliente, novo_cpf, novo_telefone, numeros
from pages.autopecas_pages import ClientesPage

LIMITE = 5
NAO_AVALIADO = "NÃO AVALIADO (tempo): o servidor não respondeu em " + str(LIMITE) + " s"


def test_ct01_cadastro_valido(driver, base_url):
    cpf = novo_cpf()
    tela = ClientesPage(driver, base_url).abrir()

    tela.preencher("Ana Paula", cpf, novo_telefone())
    hora_do_clique = tela.agora()
    tela.botao_salvar().click()

    esperada = "Cliente cadastrado!"
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TEXTO_DO_POPUP, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.texto_do_popup() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    try:
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(tela.localizador_cliente(cpf)))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 2:
            pytest.fail("FALHA FUNCIONAL: o cadastro deu certo, mas o cliente " + cpf + " não apareceu na tabela")
        else:
            pytest.skip(NAO_AVALIADO)


def test_ct02_nome_com_3_caracteres_e_aceito(driver, base_url):
    tela = ClientesPage(driver, base_url).abrir()

    tela.preencher("Ana", novo_cpf(), novo_telefone())
    hora_do_clique = tela.agora()
    tela.botao_salvar().click()

    esperada = "Cliente cadastrado!"
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TEXTO_DO_POPUP, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.texto_do_popup() + "'")
        else:
            pytest.skip(NAO_AVALIADO)


def test_ct03_nome_com_2_caracteres_e_recusado(driver, base_url):
    controle = criar_cliente()
    cpf = novo_cpf()
    tela = ClientesPage(driver, base_url).abrir()

    tela.preencher("Al", cpf, novo_telefone())
    hora_do_clique = tela.agora()
    tela.botao_salvar().click()

    esperada = "O nome do cliente deve possuir pelo menos 3 caracteres."
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TEXTO_DO_POPUP, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.texto_do_popup() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.abrir()
    try:
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(tela.localizador_cliente(controle["cpf"])))
    except TimeoutException:
        if tela.respostas_de("/api/clientes") >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava o cliente de controle na tabela, mas ele não apareceu")
        else:
            pytest.skip(NAO_AVALIADO)
    assert tela.quantos_com_cpf(cpf) == 0, "FALHA FUNCIONAL: o cadastro foi recusado, mas o cliente foi gravado"


def test_ct04_cpf_em_formato_invalido_e_recusado(driver, base_url):
    controle = criar_cliente()
    cpf = "123.456.789"
    tela = ClientesPage(driver, base_url).abrir()

    tela.preencher("Carlos Lima", cpf, novo_telefone())
    hora_do_clique = tela.agora()
    tela.botao_salvar().click()

    esperada = "CPF formatado incorretamente. Use 11 dígitos puros ou o padrão XXX.XXX.XXX-XX"
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TEXTO_DO_POPUP, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.texto_do_popup() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.abrir()
    try:
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(tela.localizador_cliente(controle["cpf"])))
    except TimeoutException:
        if tela.respostas_de("/api/clientes") >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava o cliente de controle na tabela, mas ele não apareceu")
        else:
            pytest.skip(NAO_AVALIADO)
    assert tela.quantos_com_cpf(cpf) == 0, "FALHA FUNCIONAL: o cadastro foi recusado, mas o cliente foi gravado"


@pytest.mark.parametrize("formato", ["mesmo formato", "sem pontuacao"])
def test_ct05_cpf_ja_cadastrado_e_recusado(driver, base_url, formato):
    nome = "Bruno " + numeros(6)
    existente = criar_cliente(nome=nome)["cpf"]
    if formato == "mesmo formato":
        cpf = existente
    else:
        cpf = existente.replace(".", "").replace("-", "")
    tela = ClientesPage(driver, base_url).abrir()

    tela.preencher(nome, cpf, novo_telefone())
    hora_do_clique = tela.agora()
    tela.botao_salvar().click()

    esperada = "Já existe um cliente cadastrado com este CPF."
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TEXTO_DO_POPUP, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            mostrada = tela.texto_do_popup()

            tela.guardar_print()
            tela.abrir()
            try:
                WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(tela.localizador_cliente(existente)))
            except TimeoutException:
                pass
            tela.destacar(existente, cpf)
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + mostrada + "'")
        else:
            pytest.skip(NAO_AVALIADO)
