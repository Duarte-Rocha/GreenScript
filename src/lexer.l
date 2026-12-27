%{
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "parser.tab.h"

int lexical_error = 0;

static int estufa_valida(const char *lexema);
static void reportar_erro_lexico(const char *lexema);
%}

%option noyywrap
%option yylineno
%option nodefault
%option nounput
%option noinput

DIGITO [0-9]
LETRA [A-Za-z]

%%

"#"[^\r\n]*             { /* comentario ate fim da linha */ }
\r\n                    { /* fim de linha */ }
\n                      { /* fim de linha */ }
[ \t]+                  { /* separadores */ }

"PROGRAMA"              { return PROGRAMA; }
"LIGAR"                 { return LIGAR; }
"DESLIGAR"              { return DESLIGAR; }
"ABRIR"                 { return ABRIR; }
"FECHAR"                { return FECHAR; }
"PARAR"                 { return PARAR; }
"AQUECER"               { return AQUECER; }
"REGAR"                 { return REGAR; }
"ESPERAR"               { return ESPERAR; }
"REPETIR"               { return REPETIR; }
"SE"                    { return SE; }
"SENAO"                 { return SENAO; }
"HUMIDADE"              { return HUMIDADE; }

"EST-"[A-Za-z0-9_]*     {
    if (!estufa_valida(yytext)) {
        reportar_erro_lexico(yytext);
        return 0;
    }
    return ID_ESTUFA;
}

0                       { return INTEIRO; }
[1-9][0-9]*             { return INTEIRO; }
[0-9]+                  { reportar_erro_lexico(yytext); return 0; }

"<="                    { return MENOR_IGUAL; }
">="                    { return MAIOR_IGUAL; }
"=="                    { return IGUAL; }
"!="                    { return DIFERENTE; }
"<"                     { return MENOR; }
">"                     { return MAIOR; }
"+"                     { return MAIS; }
"-"                     { return MENOS; }
"*"                     { return VEZES; }

"("                     { return ABRE_PAR; }
")"                     { return FECHA_PAR; }
"{"                     { return ABRE_CHAVETA; }
"}"                     { return FECHA_CHAVETA; }
","                     { return VIRGULA; }
";"                     { return PONTO_VIRG; }

[A-Za-z_][A-Za-z0-9_]*  { reportar_erro_lexico(yytext); return 0; }
.                       { reportar_erro_lexico(yytext); return 0; }

<<EOF>>                 { return 0; }

%%

static int estufa_valida(const char *lexema)
{
    size_t i;

    if (strlen(lexema) != 8)
        return 0;
    if (lexema[0] != 'E' || lexema[1] != 'S' || lexema[2] != 'T' || lexema[3] != '-')
        return 0;
    if (!((lexema[4] >= 'A' && lexema[4] <= 'Z') &&
          (lexema[5] >= 'A' && lexema[5] <= 'Z')))
        return 0;
    for (i = 6; i < 8; i++) {
        if (lexema[i] < '0' || lexema[i] > '9')
            return 0;
    }
    return 1;
}

static void reportar_erro_lexico(const char *lexema)
{
    lexical_error = 1;
    fprintf(stderr, "Erro lexical na linha %d: %s\n", yylineno, lexema);
}
