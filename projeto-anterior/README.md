# Projeto anterior - AutoPeças

Solução da equipe, no sistema desenvolvido pela própria equipe.

Sistema: AutoPeças (Node + PostgreSQL + telas HTML), em `sistemas/sistema_C_autopecas` (como ligar: README da raiz).

## O que é testado

Dois fluxos, pela tela: cadastro de cliente e pedido.

## Como a tela responde ao clique

Como no Pacote B, as telas não trocam de página: o JavaScript pede os dados à API (fetch) e mostra o
resultado num pop-up (Sucesso ou Erro).

Por isso, o sinal de que o servidor respondeu vem do navegador: ele guarda uma
lista das requisições que já tiveram resposta (Resource Timing), com a hora em que cada pedido foi feito.
O teste anota a hora do clique e pergunta quantas respostas chegaram de pedidos feitos depois dela.

## Como cada teste classifica o resultado

1. Ação: preencher e clicar, anotando a hora do clique.
2. O pop-up mostra a mensagem que a regra manda? O teste espera até 5 s. Se não mostrar, pergunta ao navegador:
   - nenhuma resposta depois do clique: o servidor não respondeu, o caso é NÃO AVALIADO (tempo) e o teste é pulado;
   - alguma resposta: o servidor respondeu e a tela não mostrou o esperado, então é FALHA FUNCIONAL.

## Casos

| Caso | Regra | O que avalia |
|---|---|---|
| CT01 | Cadastro de cliente | cadastro válido mostra "Cliente cadastrado!" e o cliente aparece na tabela |
| CT02 | Nome com pelo menos 3 caracteres | 3 caracteres (limite) é aceito |
| CT03 | Nome com pelo menos 3 caracteres | 2 caracteres é recusado e nada é gravado |
| CT04 | Formato do CPF | CPF incompleto é recusado e nada é gravado |
| CT05a / CT05b | CPF único | o mesmo CPF é recusado, no mesmo formato e sem pontuação |
| CT06 | Pedido novo | 2 unidades de R$ 50,00: total R$ 100,00 e pedido PENDENTE |
| CT07 | Estoque | pedir 6 com 5 em estoque é recusado e o estoque não muda |
| CT08 | Status | um pedido PENDENTE não pode ir direto para FINALIZADO |
| CT09 | Cancelamento | cancelar o pedido devolve as peças ao estoque |

Detalhes de cada caso (técnica, dados, passos e evidência): `matriz_casos_autopecas.csv`.

## Organização

- `test_clientes.py` (CT01 a CT05) e `test_pedidos.py` (CT06 a CT09): os casos, com as esperas e os asserts
- `pages/autopecas_pages.py`: os Page Objects (Clientes, Pedidos e Peças) e o que as telas têm em comum
  (o pop-up e as perguntas ao navegador)
- `dados.py`: prepara clientes, peças e pedidos pela API
- `conftest.py`: abre e fecha o Chrome; com `--execucao N`, salva os prints das falhas em `resultados/projeto-anterior/evidencias_execucao_N`

## Como rodar

Com o AutoPeças ligado. Antes de cada execução, zerar o banco (na pasta do sistema: `docker compose down` e `docker compose up -d`).
Nesta pasta e com o .venv ativado, trocando o número a cada execução (1, 2 e 3):

    python -m pytest -v -rs --execucao 1 --html=..\resultados\projeto-anterior\execucao_1.html --self-contained-html

## Resultado

`resultados/projeto-anterior/execucao_1.html`, `_2` e `_3`: 9 casos aprovados e 1 reprovado nas 3 execuções.
O CT05b encontrou um defeito: o sistema aceita o mesmo CPF escrito sem pontuação e cadastra um cliente duplicado.
Os prints estão em `resultados/projeto-anterior/evidencias_execucao_N`.
