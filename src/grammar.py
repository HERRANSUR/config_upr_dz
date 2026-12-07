"""Определение грамматики Lark"""

GRAMMAR = r"""
start: const_decl* struct

const_decl: "global" NAME "=" value ";"

struct: "struct" "{" [pair ("," pair)* ","?] "}"

pair: NAME "=" value

?value: hex_number
      | string
      | struct
      | const_ref

hex_number: HEX_NUMBER
string: STRING
const_ref: "!" "[" NAME "]"

HEX_NUMBER: /0[xX][0-9a-fA-F]+/
STRING: /q\([^)]*\)/
NAME: /[a-zA-Z][_a-zA-Z0-9]*/

SINGLE_COMMENT: /\/\/[^\n]*/
MULTI_COMMENT: /<#[\s\S]*?#>/

%ignore SINGLE_COMMENT
%ignore MULTI_COMMENT
%ignore /[ \t\f\r\n]+/
"""