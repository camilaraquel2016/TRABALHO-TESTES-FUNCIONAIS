"""Page Objects do portal de Matrícula: login, oferta de disciplinas e comprovante."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def texto_quando_aparecer(wait, localizador):
    """Espera o elemento aparecer e devolve o texto dele, ou '' se ele não aparecer."""
    try:
        return wait.until(EC.visibility_of_element_located(localizador)).text
    except TimeoutException:
        return ''


class LoginMatriculaPage:
    CAMPO_MATRICULA = (By.ID, "matricula")
    CAMPO_SENHA = (By.ID, "senha")
    BOTAO_ENTRAR = (By.ID, "btn-entrar")
    MENSAGEM_ERRO = (By.ID, "mensagem-erro")

    def __init__(self, driver, base_url):
        self.driver, self.base_url = driver, base_url
        self.wait = WebDriverWait(driver, 5)

    def abrir(self):
        self.driver.get(f"{self.base_url}/matricula/login")
        return self

    def preencher(self, matricula, senha):
        self.wait.until(EC.visibility_of_element_located(self.CAMPO_MATRICULA)).send_keys(matricula)
        self.driver.find_element(*self.CAMPO_SENHA).send_keys(senha)

    def botao_entrar(self):
        return self.driver.find_element(*self.BOTAO_ENTRAR)

    def mensagem_erro(self):
        return texto_quando_aparecer(self.wait, self.MENSAGEM_ERRO)


class DisciplinasPage:
    TITULO = (By.TAG_NAME, "h1")
    USUARIO_LOGADO = (By.ID, "usuario-logado")
    BOTAO_CONFIRMAR = (By.ID, "btn-confirmar")
    MENSAGEM_ERRO = (By.ID, "mensagem-erro")

    def __init__(self, driver, base_url):
        self.driver, self.base_url = driver, base_url
        self.wait = WebDriverWait(driver, 5)

    def abrir(self):
        self.driver.get(f"{self.base_url}/matricula/disciplinas")
        return self

    def titulo(self):
        return texto_quando_aparecer(self.wait, self.TITULO)

    def usuario_logado(self):
        return texto_quando_aparecer(self.wait, self.USUARIO_LOGADO)

    def selecionar(self, codigos):
        for codigo in codigos:
            self.wait.until(EC.element_to_be_clickable((By.ID, f"chk-{codigo}"))).click()

    def botao_confirmar(self):
        return self.driver.find_element(*self.BOTAO_CONFIRMAR)

    def mensagem_erro(self):
        return texto_quando_aparecer(self.wait, self.MENSAGEM_ERRO)

    def vagas(self, codigo):
        celula = (By.CSS_SELECTOR, f"[data-testid='disc-{codigo}'] .vagas")
        return int(self.wait.until(EC.visibility_of_element_located(celula)).text)


class ComprovantePage:
    MENSAGEM_SUCESSO = (By.ID, "mensagem-sucesso")
    COMPROVANTE = (By.ID, "comprovante")
    DISCIPLINAS = (By.ID, "disciplinas-matriculadas")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 5)

    def mensagem(self):
        return texto_quando_aparecer(self.wait, self.MENSAGEM_SUCESSO)

    def numero(self):
        return texto_quando_aparecer(self.wait, self.COMPROVANTE)

    def disciplinas(self):
        return texto_quando_aparecer(self.wait, self.DISCIPLINAS)
