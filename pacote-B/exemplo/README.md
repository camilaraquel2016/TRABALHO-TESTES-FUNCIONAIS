# Pacote B - Exemplo do professor: login

Exemplo resolvido pelo professor. A equipe executou e registrou o resultado.

Sistema: Biblioteca, do sistema B (como ligar: README da raiz).
Usuário de teste: `aluno@ads.local` / `Teste123!`.

## O que é testado

O login pela tela: preencher e-mail e senha, clicar em Entrar e conferir o que aparece.

| Caso | Regra | O que avalia |
|---|---|---|
| test_login_valido | Login válido | aparece "Bem-vindo, Aluno ADS" e a tela vai para o painel |
| test_login_invalido | Login inválido | aparece "Credenciais inválidas", a tela continua no login e não há boas-vindas |

## Organização

- `test_login.py`: os 2 casos (sem Page Object: o professor usa o Selenium direto no teste)
- `conftest.py`: abre e fecha o Chrome; tira um print quando um teste falha (arquivo original do professor)

## Como rodar

Com o sistema B ligado, nesta pasta e com o .venv ativado:

    python -m pytest -v -rs --html=..\..\resultados\pacote-B-exemplo\execucao_1.html --self-contained-html

## Resultado

`resultados/pacote-B-exemplo/execucao_1.html`: 2 casos aprovados.
