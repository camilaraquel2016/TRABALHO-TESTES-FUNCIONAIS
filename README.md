# Engenharia de Software III - Testes funcionais (Selenium + pytest)

**Equipe:** Camila Raquel e Ariele Macêdo

Testes funcionais pela interface web: um robô (Selenium) abre o navegador, preenche os campos,
clica e confere na tela se o sistema cumpre as regras de negócio.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `pacote-A/exemplo` | exemplo resolvido pelo professor: pedido na lanchonete (executado pela equipe) |
| `pacote-A/desafio` | desafio A, solução da equipe: portal de Matrícula Acadêmica |
| `pacote-B/exemplo` | exemplo resolvido pelo professor: login da Biblioteca (executado pela equipe) |
| `pacote-B/desafio` | desafio B, solução da equipe: inscrições em minicursos |
| `projeto-anterior` | testes no AutoPeças, sistema desenvolvido pela equipe em outra disciplina |
| `resultados` | relatórios HTML de cada execução e prints dos defeitos |
| `sistemas` | sistemas testados: A (Lanchonete e Matrícula), B (Biblioteca e Minicursos) e C (AutoPeças) |
| `relatorio.pdf` | relatório do Trabalho 2 |
| `slides.pdf` | slides da apresentação (pacote A) |

## Versões usadas

| Item | Versão |
|---|---|
| Sistema operacional | Windows 11 Pro |
| Python | 3.14.10 |
| Selenium | 4.53.0 |
| pytest / pytest-html | 9.2.0 / 4.2.0 |
| Navegador | Google Chrome 158 |
| AutoPeças (Docker) | PostgreSQL 16, Node 22 e nginx |

## Preparação (uma vez, nesta pasta)

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

Se o PowerShell bloquear a ativação: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## Ligar os sistemas

Cada teste precisa do seu sistema ligado antes. Use um terminal para cada sistema, com o .venv ativado.

| Sistema | Comando (nesta pasta) | Endereço |
|---|---|---|
| A - Sabor Express e Matrícula | `python sistemas\sistema_A_sabor_express_matricula\app.py` | http://localhost:5000 |
| B - Biblioteca e Minicursos | `python sistemas\sistema_B_biblioteca_minicursos\app.py` | http://127.0.0.1:8000 |

### AutoPeças com Docker (recomendado)

Precisa do Docker com o Docker Compose. Na pasta `sistemas\sistema_C_autopecas` execute:

    docker compose up -d --build     (liga: telas em http://localhost:8080, API em http://localhost:3000/api)
    docker compose down              (desliga e apaga os dados; o banco volta vazio no próximo up)

Optamos pelo Docker porque o AutoPeças tem banco PostgreSQL, back-end em Node e telas HTML: assim o sistema
inteiro sobe com um comando, e o banco é recriado vazio a cada execução, sem instalar nada além do Docker.

### AutoPeças sem Docker

1. Instalar Node.js e PostgreSQL.
2. Criar o banco e as tabelas:

        psql -U postgres -c "CREATE DATABASE autopecas"
        psql -U postgres -d autopecas -f sistemas\sistema_C_autopecas\backend\src\config\schema.sql

3. Criar `sistemas\sistema_C_autopecas\backend\.env` a partir do `.env.example`, com o usuário e a senha do PostgreSQL:

        PORT=3000
        DB_HOST=localhost
        DB_PORT=5432
        DB_USER=postgres
        DB_PASSWORD=(sua senha)
        DB_NAME=autopecas

4. Ligar a API (terminal 1) e as telas (terminal 2):

        cd sistemas\sistema_C_autopecas\backend
        npm install
        npm start

        cd sistemas\sistema_C_autopecas\frontend
        python -m http.server 8080

Os endereços ficam iguais aos do Docker (telas em 8080, API em 3000), então os testes funcionam nos dois caminhos.
Para zerar o banco sem Docker, apague e recrie o banco com os comandos do passo 2.

## Rodar os testes

Cada pasta de teste tem o seu README, com o que é testado, os casos, o comando para rodar e o resultado.

## Problemas conhecidos e soluções

| Problema | Solução |
|---|---|
| Os testes falham de forma aleatória logo depois do login | é o aviso de "senha vazada" do Chrome; o `conftest.py` já abre o Chrome em modo anônimo e desliga o gerenciador de senhas |
| `ModuleNotFoundError: No module named 'pages....'` | o pytest foi rodado na pasta errada; entre na pasta da parte (ex.: `pacote-A\desafio`) |
| Todos os testes falham com `ERR_CONNECTION_REFUSED` | o sistema daquele teste não está ligado |
