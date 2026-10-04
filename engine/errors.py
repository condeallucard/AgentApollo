from __future__ import annotations


class EngineError(Exception):
    """Erro com categoria estável, para o envelope JSON e para os testes."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"


class Report:
    """Acumula erros e avisos de validação."""

    def __init__(self) -> None:
        self.errors: list[dict] = []
        self.warnings: list[dict] = []

    def error(self, code: str, message: str, where: str | None = None) -> None:
        self.errors.append({"code": code, "message": message, "where": where})

    def warn(self, code: str, message: str, where: str | None = None) -> None:
        self.warnings.append({"code": code, "message": message, "where": where})

    def extend(self, other: "Report") -> None:
        self.errors.extend(other.errors)
        self.warnings.extend(other.warnings)

    @property
    def ok(self) -> bool:
        return not self.errors

    def codes(self) -> list[str]:
        return [e["code"] for e in self.errors]

    def warning_codes(self) -> list[str]:
        return [w["code"] for w in self.warnings]
