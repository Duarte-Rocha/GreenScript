# Plano da Fase 2 — TP2 GreenScript (Análise Lexical e Sintática)

> Documento de planeamento. Não implementa nem altera código; define o que fazer, por quem e em que ordem.

## 1. Enquadramento

O TP2 é a **continuação do TP1**, não um projeto novo. Parte do analisador léxico já existente (`src/lexer.l`, FLEX) e acrescenta-lhe um **analisador sintático** (YACC/BISON), para validar programas completos de controlo de uma estufa experimental.

- **Mantém-se:** a linguagem GreenScript, as palavras reservadas, identificadores `EST-AA01`, inteiros, operadores relacionais, chavetas e a divisão do grupo em três elementos.
- **Acrescenta-se:** token `PROGRAMA`, operadores `+ - *`, expressões com precedência/associatividade, condições com `HUMIDADE`, condicionais `SE`/`SENAO`, blocos aninhados e múltiplos programas.
- **Muda-se:** o lexer passa a devolver tokens ao parser (em vez de só imprimir), a regra do candidato lexical é adaptada (hífen = subtração fora de `EST-`) e a validação passa a abranger todo o ficheiro, distinguindo erros lexicais de sintáticos.

O objetivo **não** inclui simulação, execução, avaliação de expressões, verificação de limites nem correspondência entre identificadores. Só se valida a forma lexical e sintática.

## 2. Requisitos do protocolo (checklist)

- [ ] Gramática em BNF/EBNF com terminais, não-terminais e símbolo inicial.
- [ ] FLEX adaptado devolve tokens e localização de erros ao BISON.
- [ ] BISON reconhece programas, blocos, comandos, expressões, condições, condicionais com/sem `SENAO`, blocos aninhados e múltiplos programas.
- [ ] Precedência (`*` > `+`/`-`) e associatividade à esquerda garantidas; **sem conflitos shift/reduce ou reduce/reduce por resolver**.
- [ ] Associação inequívoca entre `SE` e `SENAO`; `SENAO SE` não admitido; no máximo um `SENAO` por condicional.
- [ ] Leitura do ficheiro por caminho na linha de comandos; conclusão da análise de todo o ficheiro.
- [ ] Distinção entre erros lexicais e sintáticos, com linha e lexema (ou indicação de fim de ficheiro).
- [ ] Mensagens de aceitação/rejeição conforme enunciado.
- [ ] Token de fim de ficheiro considerado na validação (não aceitar apenas um prefixo válido).
- [ ] ≥16 ficheiros de teste com resultados esperados (6 válidos, 2 erros lexicais, 8 sintaticamente inválidos).
- [ ] Relatório PDF (≤4 páginas): gramática, precedência/associatividade, regras dos condicionais, ligação léxico-sintático, resumo dos testes.
- [ ] ZIP autónomo `TP2_<num1>_<num2>_<num3>.zip` (`src/`, `testes/`, README, relatório), compilável sem depender da entrega do TP1.

## 3. Divisão em três elementos

### Elemento 1 -FRANCISCO — Especificação da gramática (teórico)

**Objetivo:** definir formalmente a gramática da linguagem antes de implementar.

**Responsabilidades:**
- Escrever a gramática em **BNF/EBNF**: identificar terminais, não-terminais e o símbolo inicial (`programa`).
- Modelar as produções de: programa, bloco (≥1 instrução), comandos simples, `AQUECER`, `REGAR`, `ESPERAR`, `REPETIR`, `SE`/`SENAO`, expressão, condição.
- Definir a **condição** exatamente como `HUMIDADE(inteiro) operador_relacional expressão`.
- Documentar as **decisões de precedência e associatividade** (`*` sobre `+`/`-`; mesma precedência associa à esquerda; exemplos `2 + 3 * 4` e `8 - 3 - 1`).
- Documentar a **associação `SE`/`SENAO`** e por que as chavetas a tornam inequívoca.
- Especificar as **regras lexicais adaptadas**: novo `PROGRAMA`, `+ - *`, hífen como subtração fora de `EST-`, candidato `EST-`+`[A-Za-z0-9_]*`.
- Redigir a secção teórica do relatório.

**Entregáveis:** documento de especificação (ex.: `docs/gramatica-elemento2.md`) + texto do relatório.

---

### Elemento 2 —DUARTE- Implementação FLEX + BISON (núcleo)

**Objetivo:** implementar a gramática e ligar o lexer ao parser.

**Responsabilidades:**
- Criar **`src/parser.y`** (BISON): produções da gramática, `%union`/tipos, `%left`/`%precedence` para precedência e associatividade, ação de sucesso e `yyerror`.
- **Adaptar `src/lexer.l`** (FLEX):
  - acrescentar `PROGRAMA`, `+` (`MAIS`), `-` (`MENOS`), `*` (`VEZES`);
  - `EST-` + sequência máxima `[A-Za-z0-9_]*` como candidato único; válido só se `EST-AA01`, senão um único erro;
  - fora de `EST-`, hífen é sempre subtração (`10-2` → `INTEIRO MENOS INTEIRO`);
  - devolver códigos de token ao BISON (via `parser.tab.h`), preservando linha e lexema para diagnóstico;
  - manter o reconhecimento mais longo dos operadores (`<=`, `>=`, `==`, `!=`).
- Garantir **zero conflitos** na compilação BISON (sem ocultar avisos).
- Implementar o `main`/integração: ler o ficheiro do caminho, correr `yyparse()` e imprimir a conclusão.
- Distinguir erros lexicais de sintáticos e terminar a análise no primeiro erro.
- Comandos de compilação (Makefile ou instruções no README).

**Entregáveis:** `src/parser.y`, `src/lexer.l` adaptado, `src/main.c` (ou equivalente), Makefile/instruções.

---

### Elemento 3 —DALILA- Testes, integração e relatório

**Objetivo:** validar a solução e preparar a entrega e a demonstração.

**Responsabilidades:**
- Criar **≥16 pares `.gs`/`.esperado`** em `testes/`:
  - **6 válidos:** programa mínimo; expressões e espera; repetições aninhadas (≥2 níveis); condicionais com e sem `SENAO`; condicionais aninhadas dentro de repetições; múltiplos programas.
  - **2 com erros lexicais:** candidatos malformados e caracteres desconhecidos (incluir `=` e `!` isolados).
  - **8 lexicalmente válidos mas sintaticamente inválidos:** argumentos incorretos; falta de ponto e vírgula; expressão incompleta; chaveta em falta; bloco vazio; ficheiro vazio; `SENAO` isolado; condição malformada (`HUMIDADE(2) < < 30`).
- Nos válidos cobrir: comentários/separadores variados, `10-2` sem espaços, `8-3-1`, os seis operadores relacionais, comparação sem espaços `HUMIDADE(2)<=30`, `SE` sem `SENAO` e condicionais aninhadas que evidenciem a associação de cada `SENAO`.
- Executar todos os testes, comparar com o esperado e reportar o resultado.
- Atualizar **`README.md`**: ferramentas (FLEX + BISON), comandos de compilação e execução.
- Finalizar **`relatorio.pdf`** (≤4 páginas): gramática, precedência/associatividade, regras dos condicionais, ligação léxico-sintático, resumo dos testes; identificar os estudantes.
- Montar o **ZIP final** `TP2_<num1>_<num2>_<num3>.zip` autónomo.
- Preparar a **demonstração** (~15 min).

**Entregáveis:** `testes/` + README atualizado + relatório final + ZIP + demo.

## 4. Ficheiros afetados

| Ficheiro | Ação | Elemento |
|---|---|---|
| `docs/gramatica-elemento2.md` | criar (especificação BNF/EBNF) | 1 |
| `src/parser.y` | criar (gramática BISON) | 2 |
| `src/lexer.l` | modificar (tokens + `+ - *` + hífen + integração) | 2 |
| `src/main.c` | criar/modificar (leitura do ficheiro + `yyparse`) | 2 |
| `Makefile` | criar (build flex+bison+gcc) | 2 |
| `testes/*.gs` + `*.esperado` | criar (≥16 pares) | 3 |
| `README.md` | atualizar (ferramentas e comandos) | 3 |
| `relatorio.pdf` (fontes `relatorio.tex`/`.md`) | atualizar (≤4 páginas) | 1 + 3 |
| `plano_fase2.md` | este documento | — |

## 5. Ordem de execução e dependências

1. **Elemento 1** define o esqueleto da gramática → desbloqueia o Elemento 2.
2. **Elemento 2** implementa parser + lexer; a partir daí a solução já corre.
3. **Elemento 3** prepara os testes cedo e valida o Elemento 2 quando este estabiliza; relatório e ZIP no fim.

## 6. Critérios de aceitação

- Compila com `flex`, `bison` e `gcc` **sem conflitos** e sem avisos de conflito escondidos.
- Os 6 testes válidos dão `"Análise concluída: ficheiro lexical e sintaticamente válido"`.
- Os 10 testes inválidos dão diagnóstico correto (léxico vs sintático, linha + lexema/EOF) e `"Ficheiro inválido"`.
- Expressões respeitam precedência e associatividade definidas (verificáveis na estrutura da árvore/derivação).
- `SE`/`SENAO` associa corretamente; `SENAO SE` e `SENAO` isolado rejeitados; blocos vazios rejeitados.
- Ficheiro vazio e ficheiro só com comentários → inválidos.
- ZIP compila de forma autónoma.

## 7. Notas e riscos

- **BISON não está instalado** neste ambiente (existem `flex`, `gcc`, `make`). É necessário instalar (`sudo apt install bison`) antes da fase de compilação/testes.
- Manter o ZIP **autónomo**: incluir tudo o que é preciso compilar, sem depender da entrega do TP1.

## 8. Estudantes

| Nome | Número | Elemento |
|---|---|---|
| Francisco Costa | al2025158923 | 1 |
| Duarte Rocha | al2025161684 | 2 |
| Dalila Pinto | 2025169999 | 3 |

> A distribuição por elemento é indicativa; todos devem compreender as três partes para a demonstração.
