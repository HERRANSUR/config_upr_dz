"""Парсер и трансформер для преобразования конфигурации в формат TOML."""

from typing import Any
from lark import Lark, Transformer, Token
from lark.exceptions import LarkError
import tomli_w

from src.grammar import GRAMMAR

HEX_BASE = 16
STRING_PREFIX_LEN = 2
STRING_SUFFIX_LEN = -1


class ConfigSyntaxError(Exception):
    """Исключение для синтаксических ошибок конфигурации."""


class ConfigTransformer(Transformer):
    """Трансформер дерева разбора Lark в словари Python."""

    def __init__(self) -> None:
        """Инициализирует трансформер с пустой таблицей констант."""
        super().__init__()
        self.constants: dict[str, Any] = {}

    def start(self, items: list[Any]) -> dict[str, Any]:
        """Возвращает корневой словарь из разобранных элементов."""
        return items[-1]

    def const_decl(self, items: list[Any]) -> None:
        """Сохраняет объявленную константу в таблице символов."""
        name = str(items[0])
        self.constants[name] = items[1]

    def struct(self, items: list[tuple[str, Any]]) -> dict[str, Any]:
        """Преобразует список пар ключ-значение в словарь."""
        return dict(items)

    def pair(self, items: list[Any]) -> tuple[str, Any]:
        """Возвращает кортеж из имени и значения поля."""
        return (str(items[0]), items[1])

    def hex_number(self, items: list[Token]) -> int:
        """Преобразует шестнадцатеричный токен в целое число."""
        return int(str(items[0]), HEX_BASE)

    def string(self, items: list[Token]) -> str:
        """Извлекает текст из строкового литерала формата q(...)."""
        raw = str(items[0])
        return raw[STRING_PREFIX_LEN:STRING_SUFFIX_LEN]

    def const_ref(self, items: list[Token]) -> Any:
        """Возвращает значение константы по её имени."""
        name = str(items[0])
        if name not in self.constants:
            raise ConfigSyntaxError(f"Неизвестная константа: {name}")
        return self.constants[name]


def parse_to_dict(text: str) -> dict[str, Any]:
    """Разбирает текст конфигурации в словарь Python."""
    parser = Lark(GRAMMAR, parser="lalr")
    try:
        tree = parser.parse(text)
        return ConfigTransformer().transform(tree)
    except LarkError as err:
        raise ConfigSyntaxError(f"Синтаксическая ошибка: {err}") from err


def convert_to_toml(text: str) -> str:
    """Преобразует текст конфигурации в строку формата TOML."""
    data = parse_to_dict(text)
    return tomli_w.dumps(data)