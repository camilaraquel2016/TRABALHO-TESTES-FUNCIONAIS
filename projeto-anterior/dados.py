"""Preparação de dados pela API do AutoPeças (sem passar pela tela).

O AutoPeças não tem uma rota para zerar o banco. Por isso, cada teste cria
os próprios dados, com CPF, telefone, códigos e nomes sorteados: assim um
teste não depende do outro, e a suíte roda em qualquer ordem.
"""
import json
import os
import random
import string
import urllib.request

API = os.getenv("API_URL", "http://localhost:3000/api")


def chamar(metodo, caminho, corpo=None):
    dados = json.dumps(corpo).encode() if corpo is not None else None
    pedido = urllib.request.Request(API + caminho, data=dados, method=metodo,
                                    headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=10) as resposta:
        return json.loads(resposta.read() or b"null")


def numeros(quantidade):
    return "".join(random.choices(string.digits, k=quantidade))


def novo_cpf():
    d = numeros(11)
    return d[:3] + "." + d[3:6] + "." + d[6:9] + "-" + d[9:]


def novo_telefone():
    return "(86) 9" + numeros(4) + "-" + numeros(4)


def criar_cliente(nome=None, cpf=None):
    """Cadastra um cliente (com nome único, se nenhum for dado). Devolve o cliente (com id, nome e cpf)."""
    return chamar("POST", "/clientes", {
        "nome": nome or ("Cliente " + numeros(6)),
        "cpf": cpf or novo_cpf(),
        "telefone": novo_telefone(),
    })


def criar_peca(preco, estoque):
    """Cadastra uma categoria e uma peça novas. Devolve a peça (com id, codigo e nome)."""
    categoria = chamar("POST", "/categorias", {"nome": "Categoria " + numeros(6)})
    codigo = "T-" + numeros(6)
    return chamar("POST", "/pecas", {
        "codigo": codigo,
        "nome": "Peça de teste " + codigo,
        "categoria_id": categoria["id"],
        "preco": preco,
        "qtd_estoque": estoque,
    })


def criar_pedido(cliente_id, peca_id, quantidade):
    """Cria um pedido (status PENDENTE). Devolve o pedido (com id e numero)."""
    return chamar("POST", "/pedidos", {
        "cliente_id": cliente_id,
        "itens": [{"peca_id": peca_id, "quantidade": quantidade}],
    })
