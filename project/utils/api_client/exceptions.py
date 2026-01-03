class APIError(Exception):
    """Genel API hatası."""
    pass


class NotFoundError(APIError):
    """404 durumları için özel hata."""
    pass


class ValidationError(APIError):
    """400 durumları için özel hata."""
    pass
