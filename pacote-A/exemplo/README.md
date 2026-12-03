# Pacote A - Exemplo do professor: fluxo de pedido (Sabor Express)

Exemplo resolvido pelo professor. A equipe executou e registrou o resultado.

Sistema: lanchonete Sabor Express, do sistema A (como ligar: README da raiz).
Usuário de teste: `aluno` / `123456`.

## O que é testado

O fluxo de pedido pela tela: login, cardápio, carrinho e confirmação.
Cada clique envia o formulário ao servidor, que devolve uma página nova já pronta.
A fixture `carrinho_com_itens` prepara o cenário comum: faz login e coloca
2 X-Burger (R$ 22,90) e 1 Suco de Cajá (R$ 9,00) no carrinho.

| Caso | Regra | O que avalia |
|---|---|---|
| CT01 | Pedido válido | o carrinho mostra 2 linhas e total R$ 54,80; ao finalizar com endereço e pix, aparece a confirmação com o mesmo total |
| CT02 | Endereço obrigatório | finalizar sem endereço mostra "Informe um endereço de entrega válido." |
| CT03 | Pagamento obrigatório | finalizar sem forma de pagamento mostra "Selecione a forma de pagamento." |
| CT04 | Carrinho esvaziado | depois de um pedido confirmado, o carrinho fica vazio |
| CT05 | Acesso protegido | abrir o carrinho sem login leva para a tela de login |

## Organização

- `test_fluxo_pedido.py`: a fixture `carrinho_com_itens` e os 5 casos
- `pages/`: Page Objects de cada tela (login, cardápio, carrinho e confirmação)
- `conftest.py`: abre e fecha o Chrome; tira um print quando um teste falha.
  Única alteração da equipe no exemplo: desligar o aviso de senha do Chrome,
  que aparecia depois do login e atrapalhava os cliques.

## Como rodar

Com o sistema A ligado, nesta pasta e com o .venv ativado:

    python -m pytest -v -rs --html=..\..\resultados\pacote-A-exemplo\execucao_1.html --self-contained-html

## Resultado

`resultados/pacote-A-exemplo/execucao_1.html`: 5 casos aprovados.
