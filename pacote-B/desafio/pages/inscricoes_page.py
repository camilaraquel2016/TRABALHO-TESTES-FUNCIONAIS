"""Page Object da tela de inscrições em minicursos."""
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select


class InscricoesPage:
    CAMPO_NOME = (By.ID, 'nome')
    CAMPO_EMAIL = (By.ID, 'email')
    SELECT_CURSO = (By.ID, 'curso')
    BOTAO_CONFIRMAR = (By.ID, 'confirmar')
    MENSAGEM_SUCESSO = (By.ID, 'sucesso')
    MENSAGEM_ERRO = (By.ID, 'erro')
    LISTA = (By.ID, 'lista')

    def __init__(self, driver, base_url):
        self.driver, self.base_url = driver, base_url

    def abrir(self):
        self.driver.get(self.base_url + '/inscricoes')
        return self

    def recarregar(self):
        """Abre a tela de novo, como um usuário faria."""
        self.driver.refresh()

    def preencher(self, nome, email, curso):
        """Preenche o formulário. Use None para deixar um campo sem preencher."""
        if nome is not None:
            self.driver.find_element(*self.CAMPO_NOME).send_keys(nome)
        if email is not None:
            self.driver.find_element(*self.CAMPO_EMAIL).send_keys(email)
        if curso is not None:
            Select(self.driver.find_element(*self.SELECT_CURSO)).select_by_value(curso)

    def botao_confirmar(self):
        return self.driver.find_element(*self.BOTAO_CONFIRMAR)

    def localizador_cancelar(self, id_inscricao):
        """Onde fica o botão Cancelar de uma inscrição."""
        return (By.CSS_SELECTOR, f'[data-testid="cancelar-{id_inscricao}"]')

    def agora(self):
        """A hora atual da página, em milissegundos desde que ela abriu."""
        return self.driver.execute_script('return performance.now();')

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

    def mensagem_sucesso(self):
        """O que está escrito agora na caixinha de sucesso, ou um aviso se ela não existir."""
        try:
            return self.driver.find_element(*self.MENSAGEM_SUCESSO).text
        except NoSuchElementException:
            return '(a caixinha de sucesso não existe na tela)'

    def mensagem_erro(self):
        """O que está escrito agora na caixinha de erro, ou um aviso se ela não existir."""
        try:
            return self.driver.find_element(*self.MENSAGEM_ERRO).text
        except NoSuchElementException:
            return '(a caixinha de erro não existe na tela)'

    def texto_da_lista(self):
        return self.driver.find_element(*self.LISTA).text
