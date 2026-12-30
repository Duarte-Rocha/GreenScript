#!/bin/sh
# Cria o ZIP de entrega do TP2 (correr na raiz do projeto).
set -e
ZIP=TP2_2025158923_2025161684_2025169999.zip
rm -f "$ZIP"
zip -r "$ZIP" src/lexer.l src/parser.y $( [ -f src/main.c ] && echo src/main.c ) \
    $( [ -f Makefile ] && echo Makefile ) testes README.md relatorio.pdf
echo "Criado $ZIP"
