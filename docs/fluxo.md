# Fluxo de execução normal (sem Makefile)

Este diagrama descreve o fluxo de uma execução normal do `greenscript`, assumindo que os comandos são introduzidos **um de cada vez no terminal** (sem usar `make`), a partir da raiz do projeto.

```mermaid
flowchart TD
    start([Início]) --> B1

    subgraph COMP["1. Compilação (comandos manuais, por esta ordem)"]
        B1["<b>bison</b><br/>bison -d -o src/parser.tab.c src/parser.y"]
        B1 --> G1["Gera:<br/>src/parser.tab.c<br/>src/parser.tab.h"]
        G1 --> F1

        F1["<b>flex</b><br/>flex -o src/lex.yy.c src/lexer.l"]
        F1 --> G2["Gera:<br/>src/lex.yy.c<br/>(inclui parser.tab.h)"]
        G2 --> C1

        C1["<b>gcc</b><br/>gcc -o greenscript src/parser.tab.c<br/>src/lex.yy.c src/main.c"]
        C1 --> G3["Gera:<br/>./greenscript (executável)"]
    end

    G3 --> R1

    subgraph RUN["2. Execução"]
        R1["<b>./greenscript</b> testes/01_programa_minimo.gs"]
        R1 --> M1["main() abre o ficheiro<br/>e chama yyparse()"]
    end

    M1 --> L1

    subgraph PARSE["3. Análise interna (lexer + parser)"]
        L1["BISON pede token:<br/>yylex()"]
        L1 --> L2{"yylex()<br/>lexer.l"}
        L2 -->|token válido| L3{"BISON valida<br/>a gramática"}
        L2 -->|caractere/candidato inválido| E1["Erro lexical<br/>(linha + lexema)"]
        L3 -->|reduz à raiz| L4{"mais tokens?"}
        L3 -->|token inesperado| E2["Erro sintático<br/>(linha + lexema ou EOF)"]
        L4 -->|sim| L1
        L4 -->|não| OK1["Análise concluída"]
        E1 --> BAD
        E2 --> BAD
        OK1 --> GOOD
    end

    GOOD["stdout:<br/>Análise concluída:<br/>ficheiro lexical e<br/>sintaticamente válido<br/>exit 0"]
    BAD["stdout: Ficheiro inválido<br/>stderr: diagnóstico<br/>exit 1"]
```

## Comandos, um a um

```bash
# 1. Gerar o parser (BISON) — cria parser.tab.c e parser.tab.h
bison -d -o src/parser.tab.c src/parser.y

# 2. Gerar o lexer (FLEX) — cria lex.yy.c (precisa de parser.tab.h)
flex -o src/lex.yy.c src/lexer.l

# 3. Compilar tudo num executável
gcc -o greenscript src/parser.tab.c src/lex.yy.c src/main.c

# 4. Executar um teste
./greenscript testes/01_programa_minimo.gs

# 5. (opcional) Correr toda a suite de testes
sh testes/correr_testes.sh ./greenscript
```

## Notas

- A ordem importa: o `flex` gera `lex.yy.c` que faz `#include "parser.tab.h"`, por isso o `bison` tem de correr **antes** do `flex`.
- A saída do programa distingue três situações: ficheiro válido (exit 0), erro lexical (linha + lexema) e erro sintático (linha + token ou EOF). Em todos os casos de erro o programa termina com `Ficheiro inválido` e exit 1.
- Os ficheiros `.esperado` em `testes/` guardam a saída exata usada pelo script de comparação.
