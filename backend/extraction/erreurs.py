"""Erreurs métier : leur message peut être montré à l'utilisateur."""


class ErreurApi(Exception):
    statut = 400

    def __init__(self, message: str, attente: int | None = None):
        super().__init__(message)
        self.message = message
        self.attente = attente  # secondes, pour l'en-tête Retry-After


class RequeteInvalide(ErreurApi):
    pass


class FichierTropLourd(ErreurApi):
    statut = 413


class TropDeRequetes(ErreurApi):
    statut = 429


class ServiceOccupe(ErreurApi):
    statut = 503
