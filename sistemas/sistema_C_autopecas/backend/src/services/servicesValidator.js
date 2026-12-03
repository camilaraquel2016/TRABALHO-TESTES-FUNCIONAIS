const BusinessError = require("../exceptions/BusinessError");
const UnprocessableEntityError = require("../exceptions/UnprocessableEntityError");

class servicesValidator {

    estoqueSuficiente(disponivel, solicitado, mensagemErro) {
        if (disponivel < solicitado) {
            throw new UnprocessableEntityError(mensagemErro);
        }
    }

    statusPedidoValido(status, mensagemErro = 'Status informado é inválido.') {
        const statusValidos = ['PENDENTE', 'CONFIRMADO', 'FINALIZADO', 'CANCELADO'];
        if (!statusValidos.includes(status)) {
            throw new BusinessError(mensagemErro);
        }
    }
}

module.exports = new servicesValidator();

