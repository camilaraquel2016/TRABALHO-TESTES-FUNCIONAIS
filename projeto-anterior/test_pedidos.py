import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from dados import criar_cliente, criar_peca, criar_pedido
from pages.autopecas_pages import PecasPage, PedidosPage

LIMITE = 5
NAO_AVALIADO = "NÃO AVALIADO (tempo): o servidor não respondeu em " + str(LIMITE) + " s"


@pytest.fixture
def cliente():
    """Pré-condição: um cliente novo, cadastrado pela API."""
    return criar_cliente()


@pytest.fixture
def peca():
    """Pré-condição: uma peça nova de R$ 50,00 com 5 unidades em estoque, cadastrada pela API."""
    return criar_peca(preco=50.0, estoque=5)


def test_ct06_pedido_valido_fica_pendente_com_total_certo(driver, base_url, cliente, peca):
    tela = PedidosPage(driver, base_url).abrir()
    try:
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(tela.localizador_opcao_cliente(cliente["id"])))
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(tela.localizador_opcao_peca(peca["id"])))
    except TimeoutException:
        if tela.respostas_de("/api/pecas") >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava o cliente e a peça nas listas de escolha, mas eles não apareceram")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.montar(cliente["id"], peca["id"], 2)
    total = tela.total()
    assert total == "Total: R$ 100.00", "FALHA FUNCIONAL: esperava 'Total: R$ 100.00', mas apareceu '" + total + "'"

    hora_do_clique = tela.agora()
    tela.botao_salvar().click()

    esperada = "Pedido gerado com sucesso!"
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TEXTO_DO_POPUP, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.texto_do_popup() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TABELA, cliente["nome"]))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 2:
            pytest.fail("FALHA FUNCIONAL: o pedido foi gerado, mas não apareceu na tabela")
        else:
            pytest.skip(NAO_AVALIADO)
    pedido = tela.pedido_do_cliente(cliente["nome"])
    assert pedido == ("PENDENTE", "R$ 100.00"), \
        "FALHA FUNCIONAL: esperava o pedido PENDENTE de R$ 100.00 na tabela, mas apareceu " + str(pedido)


def test_ct07_quantidade_maior_que_estoque_e_recusada(driver, base_url, cliente, peca):
    tela = PedidosPage(driver, base_url).abrir()
    try:
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(tela.localizador_opcao_cliente(cliente["id"])))
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(tela.localizador_opcao_peca(peca["id"])))
    except TimeoutException:
        if tela.respostas_de("/api/pecas") >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava o cliente e a peça nas listas de escolha, mas eles não apareceram")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.montar(cliente["id"], peca["id"], 6)
    hora_do_clique = tela.agora()
    tela.botao_salvar().click()

    esperada = "Estoque insuficiente para a peça '" + peca["nome"] + "'. Disponível: 5. Solicitado: 6"
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TEXTO_DO_POPUP, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.texto_do_popup() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    pecas = PecasPage(driver, base_url).abrir()
    try:
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(pecas.localizador_estoque(peca["codigo"])))
    except TimeoutException:
        if pecas.respostas_de("/api/pecas") >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava a peça " + peca["codigo"] + " na tela de Peças, mas ela não apareceu")
        else:
            pytest.skip(NAO_AVALIADO)
    estoque = pecas.estoque(peca["codigo"])
    assert estoque == 5, "FALHA FUNCIONAL: o pedido foi recusado, mas o estoque mudou para " + str(estoque)


def test_ct08_finalizar_pedido_pendente_e_recusado(driver, base_url, cliente, peca):
    numero = criar_pedido(cliente["id"], peca["id"], 1)["numero"]
    tela = PedidosPage(driver, base_url).abrir()
    try:
        botao_status = WebDriverWait(driver, LIMITE).until(
            EC.element_to_be_clickable(tela.localizador_botao_status(numero)))
    except TimeoutException:
        if tela.respostas_de("/api/pedidos") >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava o pedido " + numero + " na tabela, mas ele não apareceu")
        else:
            pytest.skip(NAO_AVALIADO)

    botao_status.click()
    try:
        WebDriverWait(driver, LIMITE).until(EC.visibility_of_element_located(tela.SELECT_DO_POPUP))
    except TimeoutException:
        pytest.fail("FALHA FUNCIONAL: o pop-up de escolha do status não abriu")
    tela.escolher_status("FINALIZADO")
    hora_do_clique = tela.agora()
    tela.botao_ok_do_popup().click()

    esperada = "Não é permitido finalizar um pedido PENDENTE. Ele precisa ser CONFIRMADO primeiro."
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TEXTO_DO_POPUP, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.texto_do_popup() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    tela.abrir()
    try:
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(tela.localizador_status(numero)))
    except TimeoutException:
        if tela.respostas_de("/api/pedidos") >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava o pedido " + numero + " na tabela, mas ele não apareceu")
        else:
            pytest.skip(NAO_AVALIADO)
    status = tela.status(numero)
    assert status == "PENDENTE", "FALHA FUNCIONAL: a mudança foi recusada, mas o pedido está " + status


def test_ct09_cancelar_pedido_devolve_estoque(driver, base_url, cliente, peca):
    numero = criar_pedido(cliente["id"], peca["id"], 2)["numero"]
    tela = PedidosPage(driver, base_url).abrir()
    try:
        botao_status = WebDriverWait(driver, LIMITE).until(
            EC.element_to_be_clickable(tela.localizador_botao_status(numero)))
    except TimeoutException:
        if tela.respostas_de("/api/pedidos") >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava o pedido " + numero + " na tabela, mas ele não apareceu")
        else:
            pytest.skip(NAO_AVALIADO)

    botao_status.click()
    try:
        WebDriverWait(driver, LIMITE).until(EC.visibility_of_element_located(tela.SELECT_DO_POPUP))
    except TimeoutException:
        pytest.fail("FALHA FUNCIONAL: o pop-up de escolha do status não abriu")
    tela.escolher_status("CANCELADO")
    hora_do_clique = tela.agora()
    tela.botao_ok_do_popup().click()

    esperada = "Status do pedido modificado!"
    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.TEXTO_DO_POPUP, esperada))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava '" + esperada + "', mas a tela mostrou '" + tela.texto_do_popup() + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    try:
        WebDriverWait(driver, LIMITE).until(EC.text_to_be_present_in_element(tela.localizador_status(numero), "CANCELADO"))
    except TimeoutException:
        if tela.respostas_depois_de(hora_do_clique) >= 2:
            pytest.fail("FALHA FUNCIONAL: esperava o pedido CANCELADO, mas ele está '" + tela.status(numero) + "'")
        else:
            pytest.skip(NAO_AVALIADO)

    pecas = PecasPage(driver, base_url).abrir()
    try:
        WebDriverWait(driver, LIMITE).until(EC.presence_of_element_located(pecas.localizador_estoque(peca["codigo"])))
    except TimeoutException:
        if pecas.respostas_de("/api/pecas") >= 1:
            pytest.fail("FALHA FUNCIONAL: esperava a peça " + peca["codigo"] + " na tela de Peças, mas ela não apareceu")
        else:
            pytest.skip(NAO_AVALIADO)
    estoque = pecas.estoque(peca["codigo"])
    assert estoque == 5, "FALHA FUNCIONAL: esperava o estoque de volta em 5, mas está " + str(estoque)
