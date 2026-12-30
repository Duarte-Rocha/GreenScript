#!/bin/sh
# Corre todos os testes e compara a saida com o ficheiro .esperado.
# Uso (na raiz do projeto, depois de compilar):  sh testes/correr_testes.sh [./greenscript]
BIN=${1:-./greenscript}
DIR=$(dirname "$0")
ok=0; falhas=0
if [ ! -x "$BIN" ]; then
    echo "Executavel '$BIN' nao encontrado. Compile primeiro (ver README)."
    exit 2
fi
for gs in "$DIR"/*.gs; do
    esperado="${gs%.gs}.esperado"
    nome=$(basename "$gs")
    if "$BIN" "$gs" 2>&1 | diff -u "$esperado" - > /tmp/gs_diff.$$; then
        echo "OK     $nome"; ok=$((ok + 1))
    else
        echo "FALHOU $nome"; cat /tmp/gs_diff.$$; falhas=$((falhas + 1))
    fi
done
rm -f /tmp/gs_diff.$$
echo "Resultado: $ok passaram, $falhas falharam"
[ "$falhas" -eq 0 ]
