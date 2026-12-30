# Testes do TP2 GreenScript (análise lexical e sintática)

Cada `NN_nome.gs` tem ao lado `NN_nome.esperado`, com a saída exata do programa.
Para correr todos, na raiz do projeto e depois de compilar:

```bash
sh testes/correr_testes.sh ./greenscript
```

## Formato da saída

Os `.esperado` foram gerados com o programa do Elemento 2 (`make`) e conferidos, um a um,
com um analisador de referência escrito a partir de `docs/gramatica-elemento1.md`
(mesma linha e mesmo lexema em todos os casos).

A análise termina no primeiro erro. A saída tem uma destas formas:

| Situação | Saída |
|---|---|
| Ficheiro aceite | `Análise concluída: ficheiro lexical e sintaticamente válido` |
| Erro lexical | `Erro lexical na linha N: X` + `Ficheiro inválido` |
| Erro sintático num token | `Erro sintatico na linha N perto de 'X': syntax error, unexpected TOKEN[, expecting ...]` + `Ficheiro inválido` |
| Erro sintático no fim do ficheiro | `Erro sintatico na linha N: EOF: syntax error, unexpected end of file[, expecting ...]` + `Ficheiro inválido` |

- As mensagens de erro vão para `stderr` e `Ficheiro inválido` para `stdout`; o script junta as duas (`2>&1`).
- A parte `syntax error, unexpected ...` é gerada pelo BISON (`%define parse.error detailed`).
- `N` é a linha **do token onde o erro é detetado** (o lookahead do BISON), não a linha anterior.
  Ex.: no teste 10 falta o `;` no fim da linha 3, mas o erro é detetado em `AQUECER`, na linha 4.
- Um erro lexical só aparece quando o parser pede esse token; antes dele o ficheiro é sintaticamente válido.
- Se a gramática, o lexer ou o texto das mensagens mudarem, é preciso voltar a gerar e conferir os `.esperado`.

## Lista de testes

| # | Ficheiro | Tipo | Resultado esperado |
|---|---|---|---|
| 01 | `01_programa_minimo` | válido | aceite |
| 02 | `02_expressoes_espera` | válido (CRLF, tabs, `10-2`, `8-3-1`, `2 + 3 * 4`, parênteses, `AQUECER(1000)`, `ESPERAR(0-5)`) | aceite |
| 03 | `03_repeticoes_aninhadas` | válido (3 níveis de `REPETIR`, `REPETIR(0)`) | aceite |
| 04 | `04_condicionais_com_sem_senao` | válido (6 operadores, `HUMIDADE(2)<=30` sem espaços, `SE` sem `SENAO`, `SENAO` noutra linha) | aceite |
| 05 | `05_condicionais_em_repeticoes` | válido (`SE`/`SENAO` aninhados dentro de `REPETIR`) | aceite |
| 06 | `06_multiplos_programas` | válido (3 programas) | aceite |
| 07 | `07_erro_lexico_candidato` | erro lexical | `EST-AA001`, linha 4 |
| 08 | `08_erro_lexico_caracter` | erro lexical | `=` isolado, linha 4 |
| 09 | `09_argumentos_incorretos` | erro sintático | `LIGAR();` → `)`, linha 4 |
| 10 | `10_falta_ponto_virgula` | erro sintático | `AQUECER`, linha 4 |
| 11 | `11_expressao_incompleta` | erro sintático | `AQUECER(20 + );` → `)`, linha 4 |
| 12 | `12_chaveta_em_falta` | erro sintático | fim de ficheiro |
| 13 | `13_bloco_vazio` | erro sintático | `REPETIR(2) { }` → `}`, linha 4 |
| 14 | `14_ficheiro_vazio` | erro sintático | fim de ficheiro |
| 15 | `15_senao_isolado` | erro sintático | `SENAO`, linha 4 |
| 16 | `16_condicao_malformada` | erro sintático | `HUMIDADE(2) < < 30` → segundo `<`, linha 3 |
| 17 | `17_so_comentarios` | erro sintático | fim de ficheiro |
| 18 | `18_senao_se` | erro sintático | `SENAO SE` → `SE`, linha 5 |
| 19 | `19_ponto_virgula_apos_bloco` | erro sintático | `;` depois de `}`, linha 5 |
| 20 | `20_humidade_como_comando` | erro sintático | `HUMIDADE`, linha 4 |
| 21 | `21_erro_lexico_exclamacao` | erro lexical | `!` isolado, linha 3 |
| 22 | `22_erro_lexico_inteiro` | erro lexical | `012`, linha 4 |
| 23 | `23_programa_dentro_de_bloco` | erro sintático | `PROGRAMA`, linha 4 |

Totais: 6 válidos, 4 com erros lexicais, 13 sintaticamente inválidos (o mínimo pedido é 6 + 2 + 8).

O teste 02 está guardado com CRLF de propósito (ver `.gitattributes`); os restantes usam LF.
Os testes do TP1 (só analisador léxico) estão em `testes_tp1/` e não fazem parte da entrega do TP2.
