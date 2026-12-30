# README — Projeto GreenScript (TP2 Compiladores)

## Descrição

Analisador **lexical e sintático** da linguagem **GreenScript**, implementado em **FLEX** e **BISON**, no âmbito do Trabalho Prático 2 da unidade curricular de Compiladores (UTAD | LEI). É a continuação do TP1 (analisador léxico).

O programa lê um ficheiro `.gs`, valida-o do princípio ao fim e indica se é aceite ou, no primeiro erro, se o erro é lexical ou sintático, com a linha e o lexema (ou o fim de ficheiro). Não executa nem simula os comandos e não avalia expressões.

## Estrutura do projeto

```
GreenScript/
├── src/            # lexer.l (FLEX), parser.y (BISON) e código auxiliar
├── testes/         # ficheiros .gs, resultados .esperado e correr_testes.sh
├── docs/           # especificação da gramática (Elemento 1)
├── testes_tp1/     # testes do TP1 (só léxico), fora da entrega do TP2
├── relatorio_tp1/  # relatório do TP1, fora da entrega do TP2
├── README.md       # este ficheiro
├── relatorio.tex   # fonte LaTeX do relatório
└── relatorio.pdf   # relatório (máx. 4 páginas)
```

## Ferramentas utilizadas

- **FLEX** (2.6.4)
- **BISON** (3.8.2)
- **GCC** (13.3.0)
- **Make** (opcional)

Em Ubuntu/WSL: `sudo apt install flex bison gcc make`

## Compilação

```bash
make          # gera src/parser.tab.c, src/parser.tab.h, src/lex.yy.c e o executável greenscript
make clean    # apaga os ficheiros gerados
```

Sem `make`:

```bash
bison -d -o src/parser.tab.c src/parser.y
flex -o src/lex.yy.c src/lexer.l
gcc -o greenscript src/parser.tab.c src/lex.yy.c src/main.c
```

## Execução

```bash
./greenscript testes/01_programa_minimo.gs
```

Saída num ficheiro válido:

```
Análise concluída: ficheiro lexical e sintaticamente válido
```

Saída num ficheiro inválido (exemplos):

```
Erro lexical na linha 4: EST-AA001
Ficheiro inválido
```

```
Erro sintatico na linha 4 perto de ')': syntax error, unexpected FECHA_PAR, expecting ID_ESTUFA
Ficheiro inválido
```

```
Erro sintatico na linha 7: EOF: syntax error, unexpected end of file
Ficheiro inválido
```

## Testes

```bash
sh testes/correr_testes.sh ./greenscript
```

São 23 testes: 6 válidos, 4 com erros lexicais e 13 sintaticamente inválidos. A lista e o formato exato da saída estão em [`testes/LEIAME_testes.md`](testes/LEIAME_testes.md).

## Relatório

O `relatorio.pdf` é gerado a partir de `relatorio.tex`:

```bash
pdflatex relatorio.tex && pdflatex relatorio.tex
```

## Divisão de tarefas por elemento

| Elemento | Estudante | Tarefa |
|---|---|---|
| 1 | Francisco Costa | Gramática BNF/EBNF, precedência, `SE`/`SENAO`, secção teórica do relatório (`docs/gramatica-elemento1.md`) |
| 2 | Duarte Rocha | `src/parser.y` (BISON), adaptação de `src/lexer.l`, integração e compilação |
| 3 | Dalila Pinto | Testes e resultados esperados, README, relatório final, ZIP e demonstração |

O plano completo está em [`plano_trab2.md`](plano_trab2.md).

## Estudantes

| Nome | Número |
|------|--------|
| Francisco Costa | al2025158923 |
| Duarte Rocha | al2025161684 |
| Dalila Pinto | 2025169999 |
