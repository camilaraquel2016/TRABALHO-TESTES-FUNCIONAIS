let pecaEditando = null;

const categoriasMap = {};

async function inicializarPecas() {
    await carregarCategorias();
    await listarPecas();
}

async function carregarCategorias() {
    try {
        const resposta = await fetch(ENDPOINTS.categorias);
        const categorias = await resposta.json();
        const select = document.getElementById("categoria");

        select.innerHTML = `<option value="">Selecione uma categoria</option>`;

        categorias.forEach(categoria => {
            categoriasMap[categoria.id] = categoria.nome;
            select.innerHTML += `<option value="${categoria.id}">${categoria.nome}</option>`;
        });
    } catch (err) {
        erro("Não foi possível carregar as categorias.");
    }
}

function criarLinhaPeca(peca) {
    return `
        <tr data-testid="peca-${peca.codigo}">
            <td>${peca.codigo}</td>
            <td>${peca.nome}</td>
            <td>${categoriasMap[peca.categoria_id] ?? "—"}</td>
            <td>R$ ${Number(peca.preco).toFixed(2)}</td>
            <td data-testid="peca-estoque">${peca.qtd_estoque}</td>
            <td>${peca.situacao}</td>
            <td>
                <button
                    class="btn btn-editar"
                    onclick="editarPeca('${peca.id}','${peca.codigo}','${peca.nome}','${peca.categoria_id}','${peca.preco}','${peca.qtd_estoque}','${peca.situacao}')">
                    Editar
                </button>
                <button class="btn btn-excluir" onclick="excluirPeca('${peca.id}')">
                    Excluir
                </button>
            </td>
        </tr>
    `;
}

async function listarPecas() {
    try {
        let url = ENDPOINTS.pecas;
        const nome = document.getElementById("pesquisaNome").value.trim();

        if (nome) {
            url += `?nome=${nome}`;
        }

        const resposta = await fetch(url);
        const pecas = await resposta.json();

        document.getElementById("tabelaPecas").innerHTML =
            pecas.map(criarLinhaPeca).join("");
    } catch (err) {
        erro("Não foi possível carregar as peças.");
    }
}

async function salvarPeca() {
    const dados = {
        codigo: document.getElementById("codigo").value.trim(),
        nome: document.getElementById("nome").value.trim(),
        categoria_id: document.getElementById("categoria").value,
        preco: Number(document.getElementById("preco").value),
        qtd_estoque: Number(document.getElementById("estoque").value)
    };

    if (pecaEditando) {
        dados.situacao = document.getElementById("situacao").value;
    }

    const url = pecaEditando ? `${ENDPOINTS.pecas}/${pecaEditando}` : ENDPOINTS.pecas;
    const method = pecaEditando ? "PATCH" : "POST";

    try {
        const resposta = await fetch(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dados)
        });

        const retorno = await resposta.json();

        if (!resposta.ok) {
            erro(obterMensagemErro(retorno));
            return;
        }

        sucesso(pecaEditando ? "Peça atualizada com sucesso!" : "Peça cadastrada com sucesso!");
        limparFormulario();
        await listarPecas();
    } catch (err) {
        erro("Falha ao salvar a peça.");
    }
}

function editarPeca(id, codigo, nome, categoria, preco, estoque, situacao) {
    pecaEditando = id;

    document.getElementById("codigo").value = codigo;
    document.getElementById("nome").value = nome;
    document.getElementById("categoria").value = categoria;
    document.getElementById("preco").value = preco;
    document.getElementById("estoque").value = estoque;
    document.getElementById("situacao").value = situacao;

    document.getElementById("campoSituacao").style.display = "block";
    document.getElementById("tituloFormulario").textContent = "Editar Peça";
    document.getElementById("btnSalvar").textContent = "Atualizar Peça";
    document.getElementById("codigo").focus();
}

async function excluirPeca(id) {
    if (!(await confirmarExclusao("peça"))) {
        return;
    }

    try {
        const resposta = await fetch(`${ENDPOINTS.pecas}/${id}`, {
            method: "DELETE"
        });

        if (!resposta.ok) {
            const retorno = await resposta.json();
            erro(obterMensagemErro(retorno));
            return;
        }

        sucesso("Peça excluída com sucesso!");

        if (pecaEditando === id) {
            limparFormulario();
        }

        await listarPecas();
    } catch (err) {
        erro("Erro ao tentar excluir a peça.");
    }
}

function limparFormulario() {
    pecaEditando = null;

    document.getElementById("codigo").value = "";
    document.getElementById("nome").value = "";
    document.getElementById("categoria").value = "";
    document.getElementById("preco").value = "";
    document.getElementById("estoque").value = "";
    document.getElementById("situacao").value = "ATIVA";

    document.getElementById("campoSituacao").style.display = "none";
    document.getElementById("tituloFormulario").textContent = "Nova Peça";
    document.getElementById("btnSalvar").textContent = "Cadastrar Peça";
}

document.addEventListener("DOMContentLoaded", inicializarPecas);