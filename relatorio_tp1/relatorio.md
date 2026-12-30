# Relatório do Trabalho Prático 1 — Compiladores

**Analisador Léxico da Linguagem GreenScript**

---

## Identificação dos Estudantes

| Estudante | Número |
|-----------|--------|
| Francisco Costa | al2025158923 |
| Duarte Rocha | al2025161684 |
| Dalila Pinto | 2025169999 |

---

**Universidade de Trás-os-Montes e Alto Douro**  |  **LEI**  |  **Compiladores**  |  2024/2025

---

## 1. Introdução

Este relatório descreve a implementação de um analisador léxico para a linguagem **GreenScript**, desenvolvido no TP1 de Compiladores (UTAD, LEI). O analisador, em FLEX, identifica tokens e erros lexicais em ficheiros `.gs`, emitindo linha, categoria e lexema por token, com contagem final de tokens e erros.

A solução foi dividida em três elementos:

- **Elemento 1:** Especificação teórica (regex + AFD do ID estufa).
- **Elemento 2:** Implementação FLEX (regras, candidato máximo, *longest match*, linhas LF/CRLF).
- **Elemento 3:** Testes (8 ficheiros), validação contra referência, relatório final.

---

## 2. Especificação Léxica (Elemento 1)

### 2.1 Categorias Lexicais e Expressões Regulares

| Categoria | Expressão Regular |
|-----------|-------------------|
| Palavras reservadas | `^(LIGAR\|DESLIGAR\|ABRIR\|FECHAR\|AQUECER\|PARAR\|REGAR\|ESPERAR\|SE\|SENAO\|HUMIDADE\|REPETIR)$` |
| Identificador de estufa | `^EST-[A-Z]{2}[0-9]{2}$` |
| Inteiro | `^(0\|[1-9][0-9]*)$` |
| Delimitadores | `^[(){};,]$` |
| Operadores relacionais | `^(<\|<=\|>\|>=\|==\|!=)$` |
| Comentário | `^#(C\\{EOL})*$` (até fim de linha) |
| Espaços em branco | `^(SP\|TAB\|EOL)+$` (ignorados) |

### 2.2 Convenções Adotadas

- **Sensibilidade a maiúsculas:** as palavras reservadas só são reconhecidas na grafia maiúscula exata.
- **Fins de linha:** aceitam-se LF e CRLF; CRLF conta como uma única unidade `EOL`.
- **Operador maior ou igual:** escrito `>=` (o espaço em `> =` é considerado lapso tipográfico).
- **Inteiros:** zeros à esquerda não são permitidos (`00`, `08` são inválidos).
- **Identificadores:** exigem exatamente duas maiúsculas e dois algarismos após `EST-`.

### 2.3 Exemplos Válidos e Inválidos

| Categoria | Válidos | Inválidos |
|-----------|---------|-----------|
| Palavras reservadas | `LIGAR`, `SENAO`, `REPETIR` | `LIGA`, `LIGARX`, `ligar` |
| ID Estufa | `EST-AB12`, `EST-ZZ00` | `EST-A12`, `EST-ab12`, `EST-AB123` |
| Inteiro | `0`, `7`, `204` | `00`, `08`, `-3` |
| Delimitador | `(`, `)`, `{`, `}`, `,`, `;` | `[`, `]`, `()` |
| Operador rel. | `<`, `<=`, `>`, `>=`, `==`, `!=` | `=`, `!`, `===` |

### 2.4 AFD do Identificador de Estufa

O identificador de estufa segue o padrão `EST-` + duas maiúsculas + dois algarismos. O AFD correspondente tem:

- **Alfabeto Σ:** particionado nas classes `E`, `S`, `T`, `H(-)`, `M` (maiúsculas exceto E,S,T), `D` (algarismos), `O` (outros).
- **Estados:** `Q={q0,q1,...,q8,q⊥}`, inicial `q0`, final `F={q8}`, erro `q⊥`.
- **Transições:** o único percurso de aceitação consome sequencialmente `E`, `S`, `T`, `-`, `[A-Z]`, `[A-Z]`, `[0-9]`, `[0-9]`. Qualquer desvio conduz a `q⊥`, que possui ciclo para todos os símbolos. De `q8`, qualquer símbolo adicional também vai para `q⊥`.

**Diagrama simplificado:**

```
--> (q0) --E--> (q1) --S--> (q2) --T--> (q3) --[-]--> (q4)
    --[A-Z]--> (q5) --[A-Z]--> (q6) --[0-9]--> (q7) --[0-9]--> ((q8))
```

O autómato aceita apenas cadeias que terminam exatamente em `q8` (ex.: `EST-AB12`). Rejeita incompletas (`EST-AB1`), com minúsculas (`EST-ab12`), posições incorretas (`EST-A912`) ou sufixos (`EST-AB123`).

---

## 3. Implementação em FLEX (Elemento 2)

### 3.1 Estrutura do Ficheiro `src/lexer.l`

O analisador foi implementado num único ficheiro FLEX com as secções padrão: definições, regras e código de utilizador.

### 3.2 Definições e Opções

```flex
%option noyywrap
%option yylineno
%option nodefault

MAIUSCULA   [A-Z]
ALGARISMO   [0-9]
LETRA_DIG_HIFEN_USCORE [A-Za-z0-9_-]

ID_ESTUFA   EST-{MAIUSCULA}{2}{ALGARISMO}{2}
INTEIRO     0|[1-9]{ALGARISMO}*
CANDIDATO   {LETRA_DIG_HIFEN_USCORE}+
```

As opções `noyywrap` e `yylineno` simplificam a gestão de ficheiro e contagem de linhas (LF/CRLF). `nodefault` impede a regra padrão do FLEX, forçando tratamento explícito de todos os caracteres.

### 3.3 Regras de Reconhecimento

As regras estão ordenadas por prioridade: comentários e espaços em branco (ignorados), palavras reservadas (literais), identificadores de estufa, inteiros, operadores relacionais de 2 caracteres (antes dos de 1), delimitadores, e por fim o **candidato léxico máximo** e o caractere isolado `.` para erros.

```flex
"#"[^\n\r]*               { /* ignora comentario */ }
\r\n                      { /* yylineno conta o \n */ }
\n                        { /* yylineno auto */ }
[ \t]+                    { /* ignora espacos/tabs */ }

LIGAR                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }
DESLIGAR                  { emitir(CAT_PALAVRA_RESERVADA, yytext); }
ABRIR                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }
FECHAR                    { emitir(CAT_PALAVRA_RESERVADA, yytext); }
AQUECER                   { emitir(CAT_PALAVRA_RESERVADA, yytext); }
PARAR                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }
REGAR                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }
ESPERAR                   { emitir(CAT_PALAVRA_RESERVADA, yytext); }
SE                        { emitir(CAT_PALAVRA_RESERVADA, yytext); }
SENAO                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }
HUMIDADE                  { emitir(CAT_PALAVRA_RESERVADA, yytext); }
REPETIR                   { emitir(CAT_PALAVRA_RESERVADA, yytext); }

{ID_ESTUFA}               { emitir(CAT_ID_ESTUFA, yytext); }
{INTEIRO}                 { emitir(CAT_INTEIRO, yytext); }

"<="                      { emitir(CAT_MENOR_IGUAL, yytext); }
">="                      { emitir(CAT_MAIOR_IGUAL, yytext); }
"=="                      { emitir(CAT_IGUAL, yytext); }
"!="                      { emitir(CAT_DIFERENTE, yytext); }
"<"                       { emitir(CAT_MENOR, yytext); }
">"                       { emitir(CAT_MAIOR, yytext); }

"("                       { emitir(CAT_ABRE_PAR, yytext); }
")"                       { emitir(CAT_FECHA_PAR, yytext); }
"{"                       { emitir(CAT_ABRE_CHAVETA, yytext); }
"}"                       { emitir(CAT_FECHA_CHAVETA, yytext); }
","                       { emitir(CAT_VIRGULA, yytext); }
";"                       { emitir(CAT_PONTO_VIRG, yytext); }

{CANDIDATO}               { erro_lexico(yytext); }
.                         { erro_lexico(yytext); }

<<EOF>>                   { yyterminate(); }
```

### 3.4 Decisões de Implementação

- **Reconhecimento mais longo (*longest match*):** operadores de 2 caracteres (`<=`, `>=`, `==`, `!=`) aparecem antes dos de 1 caractere (`<`, `>`) para garantir o *longest match*. Exemplo: `<==` produz `<=` (token) + `=` (erro).
- **Candidato léxico máximo:** a regra `CANDIDATO` (`[A-Za-z0-9_-]+`) consome a maior sequência possível de letras, algarismos, hífen e underscore. Se não corresponder a nenhuma categoria válida (palavra reservada, ID estufa, inteiro), gera **um único erro** para toda a sequência.
- **Caracteres isolados:** a regra `.` captura qualquer caractere não reconhecido (ex.: `=`, `!`, `+`, `*`, `@`), emitindo erro individual.
- **Contagem de linhas:** `%option yylineno` trata automaticamente LF e CRLF como uma única linha.
- **Entrada por argumento:** o `main` lê o ficheiro passado como `argv[1]` e atribui a `yyin`.

### 3.5 Funções Auxiliares e `main`

```c
void emitir(const char* cat, const char* lexema) {
    printf("%d %s %s\n", yylineno, cat, lexema);
    tokens++;
}

void erro_lexico(const char* lexema) {
    printf("%d %s %s\n", yylineno, CAT_ERRO, lexema);
    erros++;
}

int main(int argc, char** argv) {
    if (argc != 2) {
        fprintf(stderr, "Uso: %s <ficheiro.gs>\n", argv[0]);
        return 1;
    }
    FILE* f = fopen(argv[1], "r");
    if (!f) {
        perror("Erro ao abrir ficheiro");
        return 1;
    }
    yyin = f;
    yylex();
    fclose(f);
    printf("Tokens: %d | Erros lexicais: %d\n", tokens, erros);
    return 0;
}
```

---

## 4. Testes e Validação (Elemento 3)

### 4.1 Conjunto de Testes Obrigatórios

Foram criados 8 ficheiros de teste em `testes/`, cobrindo todos os requisitos:

| Ficheiro | Descrição | Esperado |
|----------|-----------|----------|
| `01_comandos_simples.gs` | Comandos válidos simples | 39 tokens, 0 erros |
| `02_espera.gs` | Comando ESPERAR | 15 tokens, 0 erros |
| `03_condicao_senao_operadores.gs` | SE/SENAO + todos operadores + REPETIR c/ SE SENAO | 117 tokens, 0 erros |
| `04_sintaticamente_incorreto.gs` | Lexicalmente válido, sintaxe errada | 13 tokens, 0 erros |
| `05_erros_lexicais_igual_exclamacao.gs` | `=` e `!` isolados (em contexto válido) | 34 tokens, 3 erros |
| `06_outros_erros_lexicais.gs` | Candidatos malformados, `+`, `*`, `@`, CRLF, `<==` | 50 tokens, 10 erros |
| `07_so_comentarios_separadores.gs` | Apenas comentários/separadores | 0 tokens, 0 erros |
| `08_ficheiro_vazio.gs` | Ficheiro vazio | 0 tokens, 0 erros |

**Detalhes do teste 6 (inclui caso `<==`):**  
O ficheiro inclui `HUMIDADE <== 30;` para testar o *longest match* em operadores (produz `<=` + erro em `=`) e `SE (HUMIDADE >= 50) { ESPERAR(1); }` para validar operador `>=` sem espaços.

### 4.2 Validação

O lexer foi compilado e executado contra cada teste, comparando a saída com os ficheiros `.esperado` gerados pelo lexer de referência (`referencia.py`). Todos os testes passam, confirmando:

- Correto reconhecimento de todas as categorias válidas.
- Tratamento adequado de comentários, espaços e fins de linha (incluindo CRLF no teste 6).
- Geração de erro único para candidatos lexicais máximos inválidos.
- Detecção de `=` e `!` isolados como erros (não confundidos com `==`/`!=`).
- *Longest match* em operadores: `<==` → `<=` + erro em `=`.
- Contagem correta de tokens e erros no sumário final.

### 4.3 Exemplo de Execução (Teste 1)

```bash
$ flex -o src/lexer.c src/lexer.l
$ gcc -o greenscript src/lexer.c
$ ./greenscript testes/01_comandos_simples.gs
2 PALAVRA_RESERVADA LIGAR
2 ABRE_PAR (
2 ID_ESTUFA EST-AB12
2 FECHA_PAR )
2 PONTO_VIRG ;
3 PALAVRA_RESERVADA DESLIGAR
3 ABRE_PAR (
3 ID_ESTUFA EST-AB12
3 FECHA_PAR )
3 PONTO_VIRG ;
...
8 INTEIRO 10
8 FECHA_PAR )
8 PONTO_VIRG ;
Tokens: 39 | Erros lexicais: 0
```

---

## 5. Conclusão

O analisador léxico GreenScript foi implementado com sucesso em FLEX, cumprindo todos os requisitos do enunciado:

- Reconhece as 7 categorias lexicais definidas (palavras reservadas, ID estufa, inteiros, delimitadores, operadores, comentários, espaços).
- Implementa o candidato léxico máximo e o reconhecimento mais longo para operadores compostos.
- Trata corretamente fins de linha LF/CRLF e contagem de linhas.
- Emite diagnósticos de erro com lexema e linha, continuando a análise após erros.
- Apresenta sumário final com contagem de tokens e erros lexicais.
- Passou todos os 8 testes obrigatórios, validados contra um lexer de referência.

A separação em três elementos permitiu trabalho paralelo: especificação teórica (Elemento 1), implementação do núcleo (Elemento 2) e testes/integração (Elemento 3), com validação contínua entre as partes. O código é modular, legível e pronto para extensão na fase sintática (trabalhos futuros).

---

## Compilação e Execução

```bash
flex -o src/lexer.c src/lexer.l
gcc -o greenscript src/lexer.c
./greenscript testes/<ficheiro>.gs
```

---

## Ferramentas Utilizadas

- **FLEX** 2.6.4
- **GCC** 13.2.0

---

## Referências

- Documento de especificação teórica: `docs/especificacao-elemento1.md`
- Lexer de referência para validação: `referencia.py` (fornecido pelo docente)
- Enunciado oficial: `Compiladores_TP1_Analise_Lexical_GreenScript.pdf`