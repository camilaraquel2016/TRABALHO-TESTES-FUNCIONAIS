const AppError = require("./AppError");

class UnprocessableEntityError extends AppError {
    constructor(message) {
        super(message, 422);
    }
}

module.exports = UnprocessableEntityError;