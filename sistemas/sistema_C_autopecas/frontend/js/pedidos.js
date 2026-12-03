let itensDoPedido = [];
let clientesMap = {};

async function inicializarPedidos() {
    await carregarClientes();
    await carregarPecas();
    await listarPedidos();
}

async function carregarClientes() {
    try {
        const resposta = await fetch(ENDPOINTS.clientes);
        const clientes = await resposta.json();
        const select = document.getElementById("cliente");

        clientesMap = {};
        clientes.forEach(cliente => {
            clientesMap[cliente.id] = cliente.nome;
        });

        if (clientes.length === 0) {
            select.innerHTML = `<option value="">Nenhum cliente cadastrado</option>`;
            select.disabled = true;
            return;
        }

        select.disabled = false;
        select.innerHTML = clientes.map(cliente =>
            `<option value="${cliente.id}">${cliente.nome}</option>`
        ).join("");

        const clienteSalvo = localStorage.getItem("clienteSelecionado");
        if (clienteSalvo) {
            select.value = clienteSalvo;
        }

        select.addEventListener("change", () => {
            localStorage.setItem("clienteSelecionado", select.value);
        });
    } catch (err) {
        erro("Não foi possível carregar os clientes.");
    }
}

async function carregarPecas() {
    try {
        const resposta = await fetch(ENDPOINTS.pecas);
        const pecas = await resposta.json();
        const select = document.getElementById("peca");

        if (pecas.length === 0) {
            select.innerHTML = `<option value="">Nenhuma peça cadastrada</option>`;
            select.disabled = true;
            return;
        }

        select.disabled = false;
        select.innerHTML = pecas.map(peca =>
            `<option value="${peca.id}" data-preco="${peca.preco}">${peca.codigo} - ${peca.nome}</option>`
        ).join("");
    } catch (err) {
        erro("Não foi possível carregar as peças.");
    }
}

function adicionarItem() {
    const pecaSelect = document.getElementById("peca");
    const quantidade = Number(document.getElementById("quantidade").value);

    if (!pecaSelect.value) {
        erro("Selecione uma peça.");
        return;
    }

    if (quantidade <= 0) {
        erro("Insira uma quantidade válida.");
        return;
    }

    const preco = Number(pecaSelect.selectedOptions[0].dataset.preco);

    itensDoPedido.push({
        peca_id: pecaSelect.value,
        nome: pecaSelect.selectedOptions[0].text,
        quantidade,
        preco
    });

    document.getElementById("quantidade").value = "";
    renderizarItens();
}

function renderizarItens() {
    const tbody = document.getElementById("listaItens");

    tbody.innerHTML = itensDoPedido.map((item, index) => `
        <tr>
            <td>${item.nome}</td>
            <td>${item.quantidade}</td>
            <td>R$ ${(item.preco * item.quantidade).toFixed(2)}</td>
            <td>
                <button class="btn btn-excluir" onclick="removerItem(${index})">
                    Remover
                </button>
            </td>
        </tr>
    `).join("");

    const total = itensDoPedido.reduce((soma, item) => soma + item.preco * item.quantidade, 0);
    document.getElementById("totalPedido").textContent = `Total: R$ ${total.toFixed(2)}`;
    document.getElementById("totalPedido").style.display = total > 0 ? "block" : "none";
}

function removerItem(index) {
    itensDoPedido.splice(index, 1);
    renderizarItens();
}

async function salvarPedido() {
    const clienteSelect = document.getElementById("cliente");

    if (clienteSelect.disabled) {
        erro("Cadastre um cliente antes de criar um pedido.");
        return;
    }

    if (itensDoPedido.length === 0) {
        erro("Adicione ao menos um item ao pedido.");
        return;
    }

    const dados = {
        cliente_id: clienteSelect.value,
        itens: itensDoPedido.map(item => ({
            peca_id: item.peca_id,
            quantidade: item.quantidade
        }))
    };

    try {
        const resposta = await fetch(ENDPOINTS.pedidos, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dados)
        });

        if (!resposta.ok) {
            const retorno = await resposta.json();
            erro(obterMensagemErro(retorno));
            return;
        }

        sucesso("Pedido gerado com sucesso!");
        itensDoPedido = [];
        renderizarItens();
        await listarPedidos();
    } catch (err) {
        erro("Não foi possível registrar o pedido.");
    }
}

async function listarPedidos() {
    try {
        const resposta = await fetch(ENDPOINTS.pedidos);
        const pedidos = await resposta.json();

        document.getElementById("tabelaPedidos").innerHTML = pedidos.map(p => `
            <tr data-testid="pedido-${p.numero}">
                <td>${p.numero}</td>
                <td data-testid="pedido-cliente">${clientesMap[p.cliente_id] ?? "Cliente não encontrado"}</td>
                <td data-testid="pedido-status">${p.status}</td>
                <td data-testid="pedido-total">R$ ${Number(p.valor_total).toFixed(2)}</td>
                <td>
                    <button class="btn btn-status" data-testid="btn-status" onclick="alterarStatus('${p.id}')">
                        Status
                    </button>
                    <button class="btn btn-excluir" onclick="excluirPedido('${p.id}')">
                        Excluir
                    </button>
                </td>
            </tr>
        `).join("");
    } catch (err) {
        erro("Não foi possível carregar os pedidos.");
    }
}

async function excluirPedido(id) {
    if (!(await confirmarExclusao("pedido"))) {
        return;
    }

    try {
        const resposta = await fetch(`${ENDPOINTS.pedidos}/${id}`, {
            method: "DELETE"
        });

        if (!resposta.ok) {
            const retorno = await resposta.json();
            erro(obterMensagemErro(retorno));
            return;
        }

        sucesso("Pedido excluído com sucesso!");
        await listarPedidos();
    } catch (err) {
        erro("Erro ao tentar excluir o pedido.");
    }
}

async function alterarStatus(id) {
    const { value: statusSelecionado } = await Swal.fire({
        title: "Atualizar Status do Pedido",
        input: "select",
        inputOptions: {
            PENDENTE: "PENDENTE",
            CONFIRMADO: "CONFIRMADO",
            FINALIZADO: "FINALIZADO",
            CANCELADO: "CANCELADO"
        },
        inputPlaceholder: "Selecione o novo estado",
        showCancelButton: true,
        confirmButtonColor: "#2563eb"
    });

    if (!statusSelecionado) return;

    try {
        const resposta = await fetch(`${ENDPOINTS.pedidos}/${id}/status`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: statusSelecionado })
        });

        if (!resposta.ok) {
            const retorno = await resposta.json();
            erro(obterMensagemErro(retorno));
            return;
        }

        sucesso("Status do pedido modificado!");
        await listarPedidos();
    } catch (err) {
        erro("Erro ao alterar o status do pedido.");
    }
}

document.addEventListener("DOMContentLoaded", inicializarPedidos);