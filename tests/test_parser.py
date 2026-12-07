"""Модульные тесты для парсера конфигурационного языка."""

import pytest
from src.parser import ConfigSyntaxError, convert_to_toml, parse_to_dict


def test_hex_numbers_and_strings() -> None:
    """Проверяет разбор шестнадцатеричных чисел и строк q()."""
    text = """
    struct {
        server_port = 0x1F90,
        host_name = q(localhost),
    }
    """
    result = parse_to_dict(text)
    assert result == {"server_port": 8080, "host_name": "localhost"}


def test_comments_ignored() -> None:
    """Проверяет игнорирование однострочных и многострочных комментариев."""
    text = """
    // Однострочный комментарий
    <#
    Многострочный
    комментарий
    #>
    struct {
        flag = 0x01,
    }
    """
    assert parse_to_dict(text) == {"flag": 1}


def test_nested_structs() -> None:
    """Проверяет корректный разбор вложенных словарей."""
    text = """
    struct {
        server = struct {
            name = q(api),
            timeout = 0x1E,
        },
    }
    """
    expected = {"server": {"name": "api", "timeout": 30}}
    assert parse_to_dict(text) == expected


def test_constants_declaration_and_usage() -> None:
    """Проверяет объявление и подстановку глобальных констант."""
    text = """
    global base_port = 0x50;
    global app_name = q(MyApp);
    struct {
        name = ![app_name],
        port = ![base_port],
    }
    """
    expected = {"name": "MyApp", "port": 80}
    assert parse_to_dict(text) == expected


def test_toml_output_format() -> None:
    """Проверяет корректность генерации итоговой строки TOML."""
    text = "struct { key = q(val), num = 0xA }"
    toml_str = convert_to_toml(text)
    assert 'key = "val"' in toml_str
    assert "num = 10" in toml_str


def test_unknown_constant_raises_error() -> None:
    """Проверяет вызов ошибки при обращении к необъявленной константе."""
    text = "struct { x = ![missing] }"
    with pytest.raises(ConfigSyntaxError):
        parse_to_dict(text)


def test_invalid_syntax_raises_error() -> None:
    """Проверяет вызов ConfigSyntaxError при синтаксической ошибке."""
    text = "struct { broken = 12345 }"
    with pytest.raises(ConfigSyntaxError):
        parse_to_dict(text)