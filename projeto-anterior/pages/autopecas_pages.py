"""Page Objects do AutoPeças: telas de Clientes, Pedidos e Peças."""
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select


class Tela:
    """O que todas as telas do AutoPeças têm em comum: o pop-up e as perguntas ao navegador."""
    TEXTO_DO_POPUP = (By.ID, "swal2-html-container")

    def __init__(self, driver, base_url):
        self.driver, self.base_url = driver, base_url

    def agora(self):
        """A hora atual da página, em milissegundos desde que ela abriu."""
        return self.driver.execute_script("return performance.now();")

    def respostas_depois_de(self, hora):
        """Quantas respostas chegaram de pedidos (fetch) feitos a partir dessa hora."""
        return self.driver.execute_script("""
            let quantidade = 0;
            for (const pedido of performance.getEntriesByType('resource')) {
                if (pedido.initiatorType === 'fetch' && pedido.startTime >= arguments[0]) {
                    quantidade = quantidade + 1;
                }
            }
            return quantidade;
        """, hora)

    def respostas_de(self, trecho_do_endereco):
        """Quantas respostas chegaram de pedidos (fetch) para um endereço que contém esse trecho."""
        return self.driver.execute_script("""
            let quantidade = 0;
            for (const pedido of performance.getEntriesByType('resource')) {
                if (pedido.initiatorType === 'fetch' && pedido.name.includes(arguments[0])) {
                    quantidade = quantidade + 1;
                }
            }
            return quantidade;
        """, trecho_do_endereco)

    def texto_do_popup(self):
        """O que está escrito agora no pop-up, ou um aviso se ele não estiver na tela."""
        try:
            return self.driver.find_element(*self.TEXTO_DO_POPUP).text
        except NoSuchElementException:
            return "(nenhum pop-up na tela)"

    def guardar_print(self):
        """Guarda um print da tela agora; se o teste falhar, o conftest salva como evidência."""
        self.driver.print_da_mensagem = self.driver.get_screenshot_as_png()


class ClientesPage(Tela):
    CAMPO_NOME = (By.ID, "nome")
    CAMPO_CPF = (By.ID, "cpf")
    CAMPO_TELEFONE = (By.ID, "telefone")
    BOTAO_SALVAR = (By.ID, "btn-salvar-cliente")

    def abrir(self):
        self.driver.get(f"{self.base_url}/clientes.html")
        return self

    def preencher(self, nome, cpf, telefone):
        self.driver.find_element(*self.CAMPO_NOME).send_keys(nome)
        self.driver.find_element(*self.CAMPO_CPF).send_keys(cpf)
        self.driver.find_element(*self.CAMPO_TELEFONE).send_keys(telefone)

    def botao_salvar(self):
        return self.driver.find_element(*self.BOTAO_SALVAR)

    def localizador_cliente(self, cpf):
        """Onde fica a linha do cliente com esse CPF na tabela."""
        return (By.CSS_SELECTOR, f"[data-testid='cliente-{cpf}']")

    def quantos_com_cpf(self, cpf):
        """Quantas linhas da tabela têm exatamente esse CPF."""
        return len(self.driver.find_elements(*self.localizador_cliente(cpf)))

    def destacar(self, *cpfs):
        """Só para a evidência: contorna de vermelho as linhas desses CPFs e rola a tela até elas."""
        for cpf in cpfs:
            for linha in self.driver.find_elements(*self.localizador_cliente(cpf)):
                self.driver.execute_script(
                    "arguments[0].style.outline = '3px solid red';"
                    "arguments[0].scrollIntoView({block: 'center'});", linha)


class PedidosPage(Tela):
    SELECT_CLIENTE = (By.ID, "cliente")
    SELECT_PECA = (By.ID, "peca")
    CAMPO_QUANTIDADE = (By.ID, "quantidade")
    BOTAO_ADICIONAR = (By.ID, "btn-adicionar-item")
    BOTAO_SALVAR = (By.ID, "btn-salvar-pedido")
    TOTAL = (By.ID, "totalPedido")
    TABELA = (By.ID, "tabelaPedidos")
    SELECT_DO_POPUP = (By.CSS_SELECTOR, ".swal2-select")
    BOTAO_OK_DO_POPUP = (By.CSS_SELECTOR, ".swal2-confirm")

    def abrir(self):
        self.driver.get(f"{self.base_url}/pedidos.html")
        return self

    def localizador_opcao_cliente(self, cliente_id):
        return (By.CSS_SELECTOR, f"#cliente option[value='{cliente_id}']")

    def localizador_opcao_peca(self, peca_id):
        return (By.CSS_SELECTOR, f"#peca option[value='{peca_id}']")

    def montar(self, cliente_id, peca_id, quantidade):
        """Escolhe o cliente e a peça, digita a quantidade e clica em Adicionar Item."""
        Select(self.driver.find_element(*self.SELECT_CLIENTE)).select_by_value(cliente_id)
        Select(self.driver.find_element(*self.SELECT_PECA)).select_by_value(peca_id)
        self.driver.find_element(*self.CAMPO_QUANTIDADE).send_keys(str(quantidade))
        self.driver.find_element(*self.BOTAO_ADICIONAR).click()

    def total(self):
        """O total mostrado agora no pedido que está sendo montado."""
        return self.driver.find_element(*self.TOTAL).text

    def botao_salvar(self):
        return self.driver.find_element(*self.BOTAO_SALVAR)

    def localizador_status(self, numero):
        """Onde fica o status do pedido com esse número na tabela."""
        return (By.CSS_SELECTOR, f"[data-testid='pedido-{numero}'] [data-testid='pedido-status']")

    def localizador_botao_status(self, numero):
        """Onde fica o botão Status do pedido com esse número."""
        return (By.CSS_SELECTOR, f"[data-testid='pedido-{numero}'] [data-testid='btn-status']")

    def escolher_status(self, novo_status):
        """No pop-up de status (já aberto), escolhe o novo status."""
        Select(self.driver.find_element(*self.SELECT_DO_POPUP)).select_by_value(novo_status)

    def botao_ok_do_popup(self):
        return self.driver.find_element(*self.BOTAO_OK_DO_POPUP)

    def status(self, numero):
        """O status mostrado agora na linha do pedido ('' se a linha não existir)."""
        try:
            return self.driver.find_element(*self.localizador_status(numero)).text
        except NoSuchElementException:
            return ""

    def pedido_do_cliente(self, nome_cliente):
        """Procura na tabela o pedido do cliente. Devolve (status, total), ou None se não houver."""
        for linha in self.driver.find_elements(By.CSS_SELECTOR, "#tabelaPedidos tr"):
            cliente = linha.find_element(By.CSS_SELECTOR, "[data-testid='pedido-cliente']").text
            if cliente == nome_cliente:
                status = linha.find_element(By.CSS_SELECTOR, "[data-testid='pedido-status']").text
                total = linha.find_element(By.CSS_SELECTOR, "[data-testid='pedido-total']").text
                return status, total
        return None


class PecasPage(Tela):

    def abrir(self):
        self.driver.get(f"{self.base_url}/pecas.html")
        return self

    def localizador_estoque(self, codigo):
        """Onde fica o estoque da peça com esse código na tabela."""
        return (By.CSS_SELECTOR, f"[data-testid='peca-{codigo}'] [data-testid='peca-estoque']")

    def estoque(self, codigo):
        """O estoque mostrado agora na linha da peça (-1 se a linha não existir)."""
        try:
            return int(self.driver.find_element(*self.localizador_estoque(codigo)).text)
        except NoSuchElementException:
            return -1
