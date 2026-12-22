class ShopError(Exception):
    pass


class NotFoundError(ShopError):
    pass


class ConflictError(ShopError):
    pass


class BadRequestError(ShopError):
    pass
