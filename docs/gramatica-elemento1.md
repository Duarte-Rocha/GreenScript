# GreenScript — Especificação da gramática (Elemento 1)

## 1. Âmbito

Este documento especifica a gramática da linguagem GreenScript exigida pelo TP2, em BNF/EBNF. Define os terminais (tokens), os não-terminais, o símbolo inicial, a estrutura das produções, as decisões de precedência e associatividade e a associação entre `SE` e `SENAO`.

A especificação descreve a **forma** lexical e sintática dos programas. Não cobre simulação, execução de comandos, avaliação de expressões, verificação de limites nem correspondência entre identificadores. Uma entrada só é aceite se a análise de todo o ficheiro terminar sem erros lexicais nem sintáticos.

Este documento é a base do Elemento 2 (implementação FLEX/BISON) e da secção teórica do relatório.

## 2. Terminais (tokens) e interface léxico-sintático

O analisador sintático consome a sequência de tokens produzida pelo analisador léxico. Cada categoria lexical corresponde a um terminal simbólico. As palavras reservadas devem ser devolvidas como **tokens distintos** (não todas como `PALAVRA_RESERVADA`), para que o parser possa distingui-las.

| Categoria lexical | Lexemas | Terminal |
|---|---|---|
| Início de programa | `PROGRAMA` | `PROGRAMA` |
| Identificador de estufa | `EST-AA01` | `ID_ESTUFA` |
| Comando de ligação | `LIGAR` | `LIGAR` |
| Comandos sem argumentos | `DESLIGAR`, `ABRIR`, `FECHAR`, `PARAR` | `DESLIGAR`, `ABRIR`, `FECHAR`, `PARAR` |
| Comandos com expressões | `AQUECER`, `REGAR`, `ESPERAR` | `AQUECER`, `REGAR`, `ESPERAR` |
| Repetição | `REPETIR` | `REPETIR` |
| Condicional | `SE`, `SENAO` | `SE`, `SENAO` |
| Leitura de sensor | `HUMIDADE` | `HUMIDADE` |
| Inteiro | `0`, `7`, `204` | `INTEIRO` |
| Operadores aritméticos | `+`, `-`, `*` | `MAIS`, `MENOS`, `VEZES` |
| Operadores relacionais | `<`, `<=`, `>`, `>=`, `==`, `!=` | `MENOR`, `MENOR_IGUAL`, `MAIOR`, `MAIOR_IGUAL`, `IGUAL`, `DIFERENTE` |
| Delimitadores | `(`, `)`, `{`, `}`, `,`, `;` | `ABRE_PAR`, `FECHA_PAR`, `ABRE_CHAVETA`, `FECHA_CHAVETA`, `VIRGULA`, `PONTO_VIRG` |
| Fim de ficheiro | — | `EOF` (`$end` em BISON) |

O token `EOF` é produzido no fim da entrada e **participa na validação**: o parser só aceita quando atinge `EOF` no estado de aceitação, nunca aceitando apenas um prefixo válido do ficheiro.

## 3. Símbolo inicial e não-terminais

**Símbolo inicial:** `ficheiro` (o ficheiro completo, que pode conter um ou mais programas seguidos de `EOF`).

Não-terminais:

```
ficheiro, lista_programas, programa, bloco, lista_instrucoes,
instrucao, comando, repeticao, condicional, opcional_senao,
condicao, op_relacional, expressao, termo, fator
```

Convenção de escrita: usa-se EBNF com `{ X }` para repetição (zero ou mais ocorrências de `X`) e `[ X ]` para opcionalidade (zero ou uma ocorrência de `X`). A alternativa é `|`. Os terminais aparecem em maiúsculas; os não-terminais em minúsculas.

## 4. Gramática

### 4.1 Ficheiro e programas

```
ficheiro          ::= lista_programas EOF
lista_programas   ::= programa { programa }
programa          ::= PROGRAMA ID_ESTUFA bloco
```

Exige-se **pelo menos um programa**. Dois ou mais programas podem surgir consecutivamente, sem separador adicional. Não é permitido texto fora dos programas, exceto separadores e comentários (tratados no léxico). Um ficheiro vazio ou só com comentários é **inválido**, porque `lista_programas` exige pelo menos um `programa`.

### 4.2 Blocos e instruções

```
bloco             ::= ABRE_CHAVETA lista_instrucoes FECHA_CHAVETA
lista_instrucoes  ::= instrucao { instrucao }
instrucao         ::= comando | repeticao | condicional
```

Cada bloco contém **uma ou mais instruções** (não são admitidas instruções vazias). As chavetas são obrigatórias. Um `programa` não pode ser declarado dentro de um bloco: `programa` só aparece em `lista_programas`.

### 4.3 Comandos simples

```
comando           ::= comando_ligar
                    | comando_sem_arg
                    | comando_aquecer
                    | comando_regar
                    | comando_esperar

comando_ligar     ::= LIGAR ABRE_PAR ID_ESTUFA FECHA_PAR PONTO_VIRG

comando_sem_arg   ::= DESLIGAR ABRE_PAR FECHA_PAR PONTO_VIRG
                    | ABRIR   ABRE_PAR FECHA_PAR PONTO_VIRG
                    | FECHAR  ABRE_PAR FECHA_PAR PONTO_VIRG
                    | PARAR   ABRE_PAR FECHA_PAR PONTO_VIRG

comando_aquecer   ::= AQUECER ABRE_PAR expressao FECHA_PAR PONTO_VIRG
comando_regar     ::= REGAR ABRE_PAR expressao VIRGULA expressao FECHA_PAR PONTO_VIRG
comando_esperar   ::= ESPERAR ABRE_PAR expressao FECHA_PAR PONTO_VIRG
```

Todos os comandos simples terminam em ponto e vírgula. Os blocos `PROGRAMA`, `REPETIR`, `SE` e `SENAO` **não** levam ponto e vírgula após a chaveta final.

> Nota: `LIGAR` recebe um `ID_ESTUFA`. Que esse identificador coincida ou não com o do cabeçalho do programa é uma verificação semântica, fora do âmbito deste trabalho.

### 4.4 Repetição

```
repeticao         ::= REPETIR ABRE_PAR expressao FECHA_PAR bloco
```

O bloco é obrigatório e não pode estar vazio (garantido por `lista_instrucoes`). Repetições e condicionais podem ser aninhadas e combinadas.

### 4.5 Condicional e `SENAO`

```
condicional       ::= SE ABRE_PAR condicao FECHA_PAR bloco [ SENAO bloco ]
opcional_senao    ::= SENAO bloco          (expansão de [ SENAO bloco ])
```

O bloco `SENAO` é opcional e só pode surgir imediatamente após o bloco de um `SE` (entre ambos apenas separadores e comentários, tratados no léxico). Cada condicional admite **no máximo um** `SENAO`. A forma `SENAO SE` **não é admitida**: `opcional_senao` só aceita `SENAO bloco`; para testar uma segunda condição na alternativa, coloca-se um novo `SE` dentro do bloco `SENAO`.

### 4.6 Condições e leitura de sensores

```
condicao          ::= HUMIDADE ABRE_PAR INTEIRO FECHA_PAR op_relacional expressao
op_relacional     ::= MENOR | MENOR_IGUAL | MAIOR | MAIOR_IGUAL | IGUAL | DIFERENTE
```

A condição tem exatamente a forma `HUMIDADE(inteiro) op_relacional expressao`:

- O argumento de `HUMIDADE` é **um inteiro** (a zona), não uma expressão.
- O membro direito é uma `expressao` aritmética.
- Não são admitidos operadores lógicos, comparações encadeadas, condições booleanas isoladas, nem parênteses adicionais em torno da condição completa (além dos exigidos por `SE`).
- `HUMIDADE` só pode aparecer no membro esquerdo de uma condição; não é comando autónomo nem operando de expressões aritméticas. A gramática garante isto porque `HUMIDADE` só aparece na produção de `condicao`.

### 4.7 Expressões

```
expressao         ::= expressao MAIS  termo
                    | expressao MENOS termo
                    | termo

termo             ::= termo VEZES fator
                    | fator

fator             ::= INTEIRO
                    | ABRE_PAR expressao FECHA_PAR
```

As expressões são constituídas por inteiros sem sinal, pelos operadores binários `+`, `-` e `*` e por subexpressões entre parênteses. Não são admitidos operadores unários, divisão, números decimais, variáveis nem chamadas a funções. A gramática não calcula resultados; apenas garante a estrutura.

## 5. Precedência e associatividade

A gramática está **estratificada** em três níveis — `expressao` (adição/subtração), `termo` (multiplicação) e `fator` (inteiro ou parênteses) — o que garante a precedência e a associatividade **estruturalmente**, sem necessidade de resolver ambiguidade:

- `*` tem **maior precedência** que `+` e `-`, porque `termo` está abaixo de `expressao`.
- `+` e `-` têm a **mesma precedência**.
- Operadores com a mesma precedência **associam à esquerda**, porque as produções são recursivas à esquerda (`expressao ::= expressao MAIS termo`, `termo ::= termo VEZES fator`).

### 5.1 `2 + 3 * 4` estrutura como `2 + (3 * 4)`

```
expressao ⇒ expressao MAIS termo
          ⇒ termo MAIS termo
          ⇒ fator MAIS termo
          ⇒ 2 MAIS termo
          ⇒ 2 MAIS termo VEZES fator
          ⇒ 2 MAIS fator VEZES fator
          ⇒ 2 MAIS 3 VEZES 4
```

O operando direito de `+` é um `termo`, pelo que `3 * 4` é agrupado antes da adição: `2 + (3 * 4)`.

### 5.2 `8 - 3 - 1` estrutura como `(8 - 3) - 1`

```
expressao ⇒ expressao MENOS termo
          ⇒ (expressao MENOS termo) MENOS termo
          ⇒ ((termo) MENOS termo) MENOS termo
          ⇒ (8 - 3) - 1
```

A recursão à esquerda em `expressao` faz com que a subtração mais à esquerda seja agrupada primeiro: `(8 - 3) - 1`.

### 5.3 `2 * 3 + 4` estrutura como `(2 * 3) + 4`

```
expressao ⇒ expressao MAIS termo
          ⇒ termo MAIS termo
          ⇒ termo VEZES fator MAIS termo
          ⇒ (2 * 3) + 4
```

> Implementação: no BISON pode usar-se esta gramática estratificada (sem conflitos) ou, em alternativa, uma gramática ambígua complementada com declarações `%left MAIS MENOS` e `%left VEZES`, com `VEZES` declarado depois de `MAIS`/`MENOS`. Em qualquer dos casos, a gramática final não deve ter conflitos shift/reduce ou reduce/reduce por resolver.

## 6. Blocos, repetições e múltiplos programas

- **Blocos:** delimitados por `{ }`, com pelo menos uma instrução. Podem conter comandos simples, repetições e condicionais, aninhados e combinados.
- **Repetições aninhadas:** permitidas; `repeticao` contém um `bloco`, que contém `instrucao`, que pode voltar a ser `repeticao`. Permite pelo menos dois níveis.
- **Condicionais aninhadas em repetições:** permitidas pela mesma recursão estrutural.
- **Múltiplos programas:** `lista_programas ::= programa { programa }`; os programas surgem consecutivamente, sem separador adicional.
- **Programa dentro de bloco:** proibido; `programa` só é produzido em `lista_programas`.

## 7. Associação inequívoca entre `SE` e `SENAO`

Como as chavetas são obrigatórias em todos os blocos, o `SENAO` aparece sempre **imediatamente após o `}`** do bloco do `SE` correspondente. A produção `SE ( condicao ) bloco [ SENAO bloco ]` torna a associação determinada pela estrutura de chavetas, sem o problema clássico de *dangling else*.

Exemplo (o `SENAO` interno associa ao `SE` interno; o externo ao `SE` externo):

```
SE (HUMIDADE(1) < 30) {
    SE (HUMIDADE(2) > 70) {
        ABRIR();
    } SENAO {
        FECHAR();
    }
} SENAO {
    PARAR();
}
```

Derivação (resumida):

```
condicional
⇒ SE ( condicao ) bloco SENAO bloco
   onde o bloco do primeiro SE contém a condicional interna
⇒ SE ( HUMIDADE ( 1 ) < 30 ) { condicional } SENAO { PARAR(); }
   e a condicional interna é
⇒ SE ( HUMIDADE ( 2 ) > 70 ) { ABRIR(); } SENAO { FECHAR(); }
```

Assim, cada `SENAO` fica associado ao `SE` cujo bloco acabou de fechar. A forma `SENAO SE` não é gerável pela gramática.

## 8. Regras lexicais adaptadas

O Elemento 2 adapta o analisador léxico do TP1 do seguinte modo:

1. **Novo token** `PROGRAMA` (palavra reservada).
2. **Novos operadores** `+`, `-` e `*`, devolvidos como `MAIS`, `MENOS` e `VEZES`.
3. **Hífen como subtração fora de `EST-`.** Fora de um identificador iniciado por `EST-`, o hífen é sempre o operador de subtração. Assim, `10-2` produz `INTEIRO MENOS INTEIRO`, mesmo sem espaços.
4. **Candidato de identificador.** Ao encontrar `EST-`, consome-se o prefixo e a sequência máxima de letras, algarismos ou underscores que se lhe segue (`[A-Za-z0-9_]*`). O candidato só é válido se corresponder exatamente a `EST-[A-Z]{2}[0-9]{2}`; caso contrário, origina **um único** erro lexical. Deste modo, `EST-AA001` é um erro lexical completo.
5. **Restantes candidatos.** Nos restantes casos, consome-se a sequência máxima de letras, algarismos ou underscores e classifica-se integralmente como palavra reservada ou inteiro; se não for nenhum dos dois, assinala-se erro. Um hífen posterior à parte alfanumérica inicia um novo token (`MENOS`). Assim, `012` e `12abc` são erros lexicais completos.
6. **Caracteres sem regra.** Os restantes caracteres sem regra de reconhecimento originam um erro individual (por exemplo, `=` e `!` isolados, ou `@`).
7. **Sem conversão de inteiros.** Os inteiros não são convertidos para tipos numéricos de tamanho fixo; o trabalho exige reconhecimento, não avaliação aritmética.
8. **Comentários e espaços.** Comentários (`#` até ao fim da linha) e espaços/tabs/mudanças de linha não geram tokens e podem surgir entre tokens.

## 9. Validação de todo o ficheiro e erros

- O parser só aceita quando atinge `EOF` no estado de aceitação; não aceita um prefixo válido.
- A análise pode terminar no primeiro erro; a recuperação não é obrigatória.
- Distinguem-se **erros lexicais** de **erros sintáticos**; os diagnósticos incluem a linha e o lexema envolvido, ou a indicação de fim de ficheiro quando aplicável.
- Mensagens:
  - aceite → `Análise concluída: ficheiro lexical e sintaticamente válido`
  - rejeitado → diagnóstico + `Ficheiro inválido`

## 10. Exemplos do enunciado e resultado esperado

Os fragmentos abaixo, quando indicado, inserem-se dentro de um programa completo.

| Situação | Resultado esperado |
|---|---|
| `LIGAR();` dentro de um programa | Erro sintático: falta o identificador |
| `REGAR(2 15);` dentro de um programa | Erro sintático: falta a vírgula |
| `AQUECER(20 + );` dentro de um programa | Erro sintático: falta um operando |
| `REPETIR(2) { }` | Erro sintático: bloco vazio |
| `;` após o bloco `REPETIR` | Erro sintático: separador não permitido |
| `EST-AA001` ou `012` | Erro lexical |
| `AQUECER(1000);` dentro de um programa | Válido (não se verificam limites) |
| `REPETIR(0) { ABRIR(); }` dentro de um programa | Válido (não se avalia o número de repetições) |
| `SENAO` sem `SE` correspondente | Erro sintático |
| `SE (HUMIDADE(2) = 30) { ABRIR(); }` | Erro lexical (`=` isolado) |
| `HUMIDADE(2);` dentro de um programa | Erro sintático (consulta fora de condição) |
| `ESPERAR(0-5);` dentro de um programa | Válido (o valor não é avaliado) |

## 11. Texto pronto a integrar no relatório

A gramática de GreenScript tem como símbolo inicial `ficheiro`, definido por `ficheiro ::= lista_programas EOF`, com `lista_programas ::= programa { programa }`. Um programa é `PROGRAMA ID_ESTUFA bloco`, e cada bloco é `{ uma ou mais instruções }`. As instruções podem ser comandos simples, repetições ou condicionais.

Os comandos simples terminam em ponto e vírgula: `LIGAR(identificador);`, os comandos sem argumentos `DESLIGAR();`, `ABRIR();`, `FECHAR();` e `PARAR();`, e os comandos com expressões `AQUECER(expressao);`, `REGAR(expressao,expressao);` e `ESPERAR(expressao);`. As estruturas de bloco não levam ponto e vírgula após a chaveta: `REPETIR(expressao) { instruções }` e `SE (condicao) { instruções } [SENAO { instruções }]`.

As expressões são definidas em três níveis — `expressao`, `termo` e `fator` —, o que garante que a multiplicação tem precedência sobre a adição e a subtração e que operadores com a mesma precedência associam à esquerda. Por exemplo, `2 + 3 * 4` estrutura-se como `2 + (3 * 4)` e `8 - 3 - 1` como `(8 - 3) - 1`. As condições têm a forma fixa `HUMIDADE(inteiro) op_relacional expressao`, com um dos seis operadores `<`, `<=`, `>`, `>=`, `==` ou `!=`. Como as chavetas são obrigatórias, a associação entre `SE` e `SENAO` é determinada pela estrutura dos blocos, sem ambiguidade, e a forma `SENAO SE` não é admitida.

A ligação entre o analisador léxico e o sintático é feita devolvendo tokens distintos ao parser, com localização (linha) para os diagnósticos. O token de fim de ficheiro é considerado na validação, evitando aceitar apenas um prefixo válido. Os erros lexicais e sintáticos são distinguidos e a análise termina no primeiro erro.

## 12. Verificação de consistência

- **Terminais:** todas as categorias do enunciado têm token; `PROGRAMA`, `MAIS`, `MENOS`, `VEZES`, `EOF` foram acrescentados.
- **Não-terminais e símbolo inicial:** `ficheiro` é o símbolo inicial; todas as produções referenciam apenas terminais ou não-terminais declarados.
- **Blocos:** `lista_instrucoes` exige ≥1 instrução, cobrindo a rejeição de blocos vazios.
- **Programas:** `lista_programas` exige ≥1 programa, cobrindo a rejeição de ficheiro vazio e só com comentários.
- **Precedência/associatividade:** garantidas pela estratificação `expressao`/`termo`/`fator` com recursão à esquerda; demonstradas em 5.1–5.3.
- **Condição:** forma exata `HUMIDADE(inteiro) op_relacional expressao`; `HUMIDADE` não é comando nem operando de expressão.
- **`SE`/`SENAO`:** associação inequívoca pelas chavetas; `SENAO SE` não é gerável.
- **Regras lexicais:** candidato `EST-` válido só em `EST-[A-Z]{2}[0-9]{2}`; hífen = subtração fora de `EST-`; `10-2`, `012`, `12abc`, `EST-AA001` tratados conforme o enunciado.
- **Conflitos:** a gramática estratificada não introduz conflitos shift/reduce nem reduce/reduce; a alternativa com declarações `%left` também é apresentada.
