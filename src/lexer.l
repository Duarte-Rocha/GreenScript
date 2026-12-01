%{
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int tokens = 0;
int erros  = 0;

void emitir(const char* cat, const char* lexema);
void erro_lexico(const char* lexema);
%}

%option noyywrap
%option yylineno
%option nodefault

MAIUSCULA   [A-Z]
ALGARISMO   [0-9]
LETRA_DIG_HIFEN_USCORE [A-Za-z0-9_-]

ID_ESTUFA   EST-{MAIUSCULA}{2}{ALGARISMO}{2}
INTEIRO     0|[1-9]{ALGARISMO}*
LEXEMA_DESCONHECIDO  {LETRA_DIG_HIFEN_USCORE}+

%%

"#"[^\n\r]*               { /* ignora comentario */ }
\r\n                      { /* yylineno ja conta o \n */ }
\n                        { /* yylineno auto */ }
[ \t]+                    { /* ignora espacos/tabs */ }

LIGAR                     { emitir("PALAVRA_RESERVADA", yytext); }
DESLIGAR                  { emitir("PALAVRA_RESERVADA", yytext); }
ABRIR                     { emitir("PALAVRA_RESERVADA", yytext); }
FECHAR                    { emitir("PALAVRA_RESERVADA", yytext); }
AQUECER                   { emitir("PALAVRA_RESERVADA", yytext); }
PARAR                     { emitir("PALAVRA_RESERVADA", yytext); }
REGAR                     { emitir("PALAVRA_RESERVADA", yytext); }
ESPERAR                   { emitir("PALAVRA_RESERVADA", yytext); }
SE                        { emitir("PALAVRA_RESERVADA", yytext); }
SENAO                     { emitir("PALAVRA_RESERVADA", yytext); }
HUMIDADE                  { emitir("PALAVRA_RESERVADA", yytext); }
REPETIR                   { emitir("PALAVRA_RESERVADA", yytext); }

{ID_ESTUFA}               { emitir("ID_ESTUFA", yytext); }

{INTEIRO}                 { emitir("INTEIRO", yytext); }

"<="                      { emitir("MENOR_IGUAL", yytext); }
">="                      { emitir("MAIOR_IGUAL", yytext); }
"=="                      { emitir("IGUAL", yytext); }
"!="                      { emitir("DIFERENTE", yytext); }
"<"                       { emitir("MENOR", yytext); }
">"                       { emitir("MAIOR", yytext); }

"("                       { emitir("ABRE_PAR", yytext); }
")"                       { emitir("FECHA_PAR", yytext); }
"{"                       { emitir("ABRE_CHAVETA", yytext); }
"}"                       { emitir("FECHA_CHAVETA", yytext); }
","                       { emitir("VIRGULA", yytext); }
";"                       { emitir("PONTO_VIRG", yytext); }

{LEXEMA_DESCONHECIDO}               { erro_lexico(yytext); }

.                         { erro_lexico(yytext); }

<<EOF>>                   { yyterminate(); }

%%

void emitir(const char* cat, const char* lexema) {
    printf("%d %s %s\n", yylineno, cat, lexema);
    tokens++;
}

void erro_lexico(const char* lexema) {
    printf("%d %s %s\n", yylineno, "ERRO_LEXICO", lexema);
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