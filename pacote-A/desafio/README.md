# Pacote A - Desafio: matrícula acadêmica

Solução da equipe.

Sistema: portal de Matrícula, do sistema A (como ligar: README da raiz).
Usuário de teste: `20260001` / `senha123`.

## O que é testado

As regras R1 a R7, pela tela: login, oferta de disciplinas, confirmação e comprovante.
Antes de cada teste, o sistema é zerado pela API (vagas restauradas e matrículas apagadas).
Quando o cenário precisa de outras matrículas, elas são criadas pela API em fixtures próprias: `mob_lotada` (CT07, vagas esgotadas) e `aluno_ja_matriculado` (CT08). Se essa preparação falhar, o pytest mostra ERROR, e não FAILED.

## Como a tela responde ao clique

Neste portal, os botões Entrar e Confirmar são formulários comuns: o navegador envia os dados ao servidor,
e o servidor devolve uma página nova. Ou seja, o clique troca de página.

Por isso, o sinal de que o servidor respondeu é a página antiga sumir: o teste guarda o botão clicado e
espera ele deixar de existir (`staleness_of`). Se a página antiga sumiu, a nova chegou.

## Como cada teste classifica o resultado

1. Ação: preencher, marcar e clicar.
2. O servidor respondeu? O teste espera até 5 s a página antiga sumir.
   Se não sumir, o caso é NÃO AVALIADO (tempo) e o teste é pulado.
3. A tela mostra o que a regra manda? Se não mostra, é FALHA FUNCIONAL, com o esperado e o obtido.

O CT03 não tem clique: ele abre a oferta direto pelo endereço. Ali, o sinal é o `driver.get` terminar,
porque ele só devolve o controle quando a página final (já redirecionada) carregou.

## Casos

| Caso | Regra | O que avalia |
|---|---|---|
| CT01 | R1 - Login | login válido abre a oferta, com 20260001 no topo |
| CT02 | R1 - Login | senha errada mostra "Matrícula ou senha inválidas." |
| CT03 | R2 - Acesso | abrir a oferta sem login leva para a tela de login |
| CT04a / CT04b | R3 - Quantidade | 1 e 5 disciplinas (limites) são aceitas |
| CT05a / CT05b | R3 - Quantidade | 0 e 6 disciplinas são recusadas, com a mensagem certa e sem mudar as vagas |
| CT06 | R4 - Choque de horário | ES3 e RED (mesmo horário) são recusadas, sem mudar as vagas |
| CT07 | R5 - Vagas | MOB sem vagas mostra "Vagas esgotadas: MOB." e continua com 0 vagas |
| CT08 | R6 - Matrícula única | um aluno já matriculado não matricula de novo |
| CT09 | R7 - Sucesso | a matrícula válida gera comprovante COMP-NNNNNN com as disciplinas certas |
| CT10 | R7 - Sucesso | depois da matrícula, a disciplina mostra uma vaga a menos |

Detalhes de cada caso (técnica, dados, passos e evidência): `matriz_casos_desafio_A.csv`.

## Organização

- `test_matricula.py`: as fixtures de preparação e os testes
- `pages/matricula_pages.py`: Page Objects das telas de login, oferta e comprovante
- `conftest.py`: abre e fecha o Chrome; tira um print quando um teste falha

## Como rodar

Com o sistema A ligado, nesta pasta e com o .venv ativado. Trocar o número a cada execução (1, 2 e 3):

    python -m pytest -v -rs --html=..\..\resultados\pacote-A-desafio\execucao_1.html --self-contained-html

## Resultado

`resultados/pacote-A-desafio/execucao_1.html`, `_2` e `_3`: 12 casos aprovados nas 3 execuções.
