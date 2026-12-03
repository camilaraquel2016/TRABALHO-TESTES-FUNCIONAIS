let clienteEditando = null;

function criarLinhaCliente(cliente) {
    return `
        <tr data-testid="cliente-${cliente.cpf}">
            <td>${cliente.nome}</td>
            <td>${cliente.cpf}</td>
            <td>${cliente.telefone}</td>
            <td>
                <button class="btn btn-editar" onclick="prepararEdicao('${cliente.id}', '${cliente.nome}', '${cliente.cpf}', '${cliente.telefone}')">
                    Editar
                </button>
                <button class="btn btn-excluir" onclick="deletarCliente('${cliente.id}')">
                    Excluir
                </button>
            </td>
        </tr>
    `;
}

async function listarClientes() {
    try {
        const resposta = await fetch(ENDPOINTS.clientes);
        const clientes = await resposta.json();
        const tabela = document.getElementById("tabelaClientes");
        tabela.innerHTML = clientes.map(criarLinhaCliente).join("");
    } catch (err) {
        erro("Não foi possível carregar a lista de clientes.");
    }
}

async function salvarCliente() {
    const nome = document.getElementById("nome").value.trim();
    const cpf = document.getElementById("cpf").value.trim();
    const telefone = document.getElementById("telefone").value.trim();

    if (!nome || !cpf) {
        erro("Nome e CPF são obrigatórios.");
        return;
    }

    const dados = { nome, cpf, telefone };
    const url = clienteEditando ? `${ENDPOINTS.clientes}/${clienteEditando}` : ENDPOINTS.clientes;
    const method = clienteEditando ? "PATCH" : "POST";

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

        sucesso(clienteEditando ? "Cliente atualizado!" : "Cliente cadastrado!");
        clienteEditando = null;
        limparFormulario();
        await listarClientes();
    } catch (err) {
        erro("Falha ao salvar o cliente.");
    }
}

function prepararEdicao(id, nome, cpf, telefone) {
    clienteEditando = id;
    document.getElementById("nome").value = nome;
    document.getElementById("cpf").value = cpf;
    document.getElementById("telefone").value = telefone;
    document.querySelector(".formulario h2").textContent = "Editar Cliente";
}

async function deletarCliente(id) {
    if (!(await confirmarExclusao("cliente"))) return;

    try {
        const resposta = await fetch(`${ENDPOINTS.clientes}/${id}`, { method: "DELETE" });
        if (!resposta.ok) {
            const retorno = await resposta.json();
            erro(obterMensagemErro(retorno));
            return;
        }
        sucesso("Cliente removido com sucesso.");
        limparFormulario();
        await listarClientes();
    } catch (err) {
        erro("Erro ao tentar remover o cliente.");
    }
}

function limparFormulario() {
    clienteEditando = null;

    document.getElementById("nome").value = "";
    document.getElementById("cpf").value = "";
    document.getElementById("telefone").value = "";

    document.querySelector(".formulario h2").textContent = "Novo Cliente";
}


document.addEventListener("DOMContentLoaded", listarClientes);