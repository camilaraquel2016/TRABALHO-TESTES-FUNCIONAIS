const BASE_URL = "http://localhost:3000/api";

const ENDPOINTS = {
    categorias: `${BASE_URL}/categorias`,
    clientes: `${BASE_URL}/clientes`,
    pecas: `${BASE_URL}/pecas`,
    pedidos: `${BASE_URL}/pedidos`
};

function obterMensagemErro(dados) {
    if (dados && dados.detalhes && dados.detalhes[0]) {
        return dados.detalhes[0].mensagem;
    }
    return (dados && dados.erro) ? dados.erro : "Ocorreu um erro inesperado.";
}

function sucesso(mensagem) {
    Swal.fire({
        icon: "success",
        title: "Sucesso",
        text: mensagem,
        confirmButtonColor: "#2563eb"
    });
}

function erro(mensagem) {
    Swal.fire({
        icon: "error",
        title: "Erro",
        text: mensagem,
        confirmButtonColor: "#ef4444"
    });
}

async function confirmarExclusao(item = "registro") {
    const resultado = await Swal.fire({
        title: `Excluir ${item}?`,
        text: "Essa ação não poderá ser desfeita.",
        icon: "warning",
        showCancelButton: true,
        confirmButtonText: "Sim, excluir",
        cancelButtonText: "Cancelar",
        confirmButtonColor: "#ef4444",
        cancelButtonColor: "#6c757d"
    });
    return resultado.isConfirmed;
}