from app.exceptions import AppError


class AuthError(AppError):
    """Базовая ошибка авторизации."""


class TokenDecodeError(AuthError):
    """Токен невалиден или просрочен."""


class EmailAlreadyExistsError(AuthError):
    """Email уже существует."""


class InvalidCredentialsError(AuthError):
    """Неверный email или пароль."""
