let categoriaEditando = null;

function criarLinhaCategoria(categoria) {
    return `
        <tr>
            <td>${categoria.nome}</td>
            <td>
                <button class="btn btn-editar" onclick="prepararEdicao('${categoria.id}', '${categoria.nome}')">
                    Editar
                </button>
                <button class="btn btn-excluir" onclick="excluirCategoria('${categoria.id}')">
                    Excluir
                </button>
            </td>
        </tr>
    `;
}

async function listarCategorias() {
    try {
        const resposta = await fetch(ENDPOINTS.categorias);
        const categorias = await resposta.json();
        const tabela = document.getElementById("tabelaCategorias");
        tabela.innerHTML = categorias.map(criarLinhaCategoria).join("");
    } catch (err) {
        erro("Não foi possível carregar as categorias.");
    }
}

async function salvarCategoria() {
    const nome = document.getElementById("nomeCategoria").value.trim();

    if (!nome) {
        erro("Informe o nome da categoria.");
        return;
    }

    const url = categoriaEditando
        ? `${ENDPOINTS.categorias}/${categoriaEditando}`
        : ENDPOINTS.categorias;
    const method = categoriaEditando ? "PATCH" : "POST";

    try {
        const resposta = await fetch(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ nome })
        });

        const dados = await resposta.json();

        if (!resposta.ok) {
            erro(obterMensagemErro(dados));
            return;
        }

        sucesso(categoriaEditando ? "Categoria atualizada com sucesso!" : "Categoria cadastrada com sucesso!");
        categoriaEditando = null;
        limparFormulario();
        await listarCategorias();
    } catch (err) {
        erro("Falha ao salvar a categoria.");
    }
}

function prepararEdicao(id, nome) {
    categoriaEditando = id;
    document.getElementById("nomeCategoria").value = nome;
    document.querySelector(".formulario h2").textContent = "Editar Categoria";
}

async function excluirCategoria(id) {
    if (!(await confirmarExclusao("categoria"))) {
        return;
    }

    try {
        const resposta = await fetch(`${ENDPOINTS.categorias}/${id}`, {
            method: "DELETE"
        });

        if (!resposta.ok) {
            const dados = await resposta.json();
            erro(obterMensagemErro(dados));
            return;
        }

        sucesso("Categoria excluída com sucesso!");
        limparFormulario();
        await listarCategorias();
    } catch (err) {
        erro("Erro ao tentar excluir a categoria.");
    }
}

function limparFormulario() {
    categoriaEditando = null;
    document.getElementById("nomeCategoria").value = "";
    document.querySelector(".formulario h2").textContent = "Nova Categoria";
}

document.addEventListener("DOMContentLoaded", listarCategorias);