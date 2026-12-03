# Pacote B - Desafio: inscrições em minicursos

Solução da equipe.

Sistema: Minicursos, do sistema B (como ligar: README da raiz). A tela de inscrições não exige login.

## O que é testado

As regras de inscrição e cancelamento pela tela: nome, e-mail, curso, duplicidade, lotação e cancelamento.
Antes de cada teste, as inscrições são apagadas pela API.
Quando o cenário precisa de inscrições anteriores (duplicidade, lotação, cancelamento), elas são criadas pela API.

## Como a tela responde ao clique

Nesta tela, o botão Confirmar não envia um formulário comum: o JavaScript da página pede os dados ao servidor
(fetch) e escreve o resultado na mesma página (a mensagem e a lista). Ou seja, o clique não troca de página,
e a espera do Pacote A (a página antiga sumir) não serviria.

Por isso, o sinal de que o servidor respondeu vem do navegador: ele guarda uma lista das requisições que já
tiveram resposta (Resource Timing), com a hora em que cada pedido foi feito. O teste anota a hora do clique e
pergunta quantas respostas chegaram de pedidos feitos depois dela.

## Como cada teste classifica o resultado

1. Ação: preencher e clicar, anotando a hora do clique.
2. A tela mostra a mensagem que a regra manda? O teste espera até 5 s. Se não mostrar, pergunta ao navegador:
   - nenhuma resposta depois do clique: o servidor não respondeu, o caso é NÃO AVALIADO (tempo) e o teste é pulado;
   - alguma resposta: o servidor respondeu e a tela não mostrou o esperado, então é FALHA FUNCIONAL.

## Casos

| Caso | Regra | O que avalia |
|---|---|---|
| CT01 | Fluxo válido | inscrição aceita e a pessoa aparece na lista |
| CT02 | Duplicidade | o mesmo e-mail em outro curso é aceito |
| CT03 | Nome obrigatório | sem nome é recusado e nada é gravado |
| CT04 | E-mail | e-mail sem @ é recusado e nada é gravado |
| CT05 | Curso obrigatório | sem curso é recusado e nada é gravado |
| CT06 / CT07 | Nome de 3 a 60 caracteres | 3 e 60 caracteres (limites) são aceitos |
| CT08 / CT09 | Nome de 3 a 60 caracteres | 2 e 61 caracteres são recusados e nada é gravado |
| CT10 | Duplicidade | o mesmo e-mail no mesmo curso, em maiúsculas e com espaços, é recusado |
| CT11 | Lotação | curso com as 2 vagas ocupadas recusa a inscrição |
| CT12 | Cancelamento | cancelar libera a vaga, e outra pessoa consegue se inscrever |

Detalhes de cada caso (técnica, dados, passos e evidência): `matriz_casos_desafio_B.csv`.

## Organização

- `test_inscricoes.py`: a preparação pela API, as etapas de verificação e os casos
- `pages/inscricoes_page.py`: o Page Object da tela
- `conftest.py`: abre e fecha o Chrome; tira um print quando um teste falha (arquivo do exemplo do professor)

## Como rodar

Com o sistema B ligado, nesta pasta e com o .venv ativado. Trocar o número a cada execução (1, 2 e 3):

    python -m pytest -v -rs --html=..\..\resultados\pacote-B-desafio\execucao_1.html --self-contained-html

## Resultado

`resultados/pacote-B-desafio/execucao_1.html`, `_2` e `_3`: 12 casos aprovados nas 3 execuções.
