async function atualizarDashboard() {
    try {
        const [
            respostaCategorias,
            respostaClientes,
            respostaPecas,
            respostaPedidos
        ] = await Promise.all([
            fetch(ENDPOINTS.categorias),
            fetch(ENDPOINTS.clientes),
            fetch(ENDPOINTS.pecas),
            fetch(ENDPOINTS.pedidos)
        ]);

        const categorias = await respostaCategorias.json();
        const clientes = await respostaClientes.json();
        const pecas = await respostaPecas.json();
        const pedidos = await respostaPedidos.json();

        document.getElementById("totalCategorias").textContent = categorias.length;
        document.getElementById("totalClientes").textContent = clientes.length;
        document.getElementById("totalPecas").textContent = pecas.length;
        document.getElementById("totalPedidos").textContent = pedidos.length;

    } catch (erro) {
        console.error("Erro ao carregar dashboard:", erro);
    }
}

document.addEventListener("DOMContentLoaded", atualizarDashboard);