%{
#include <stdio.h>

extern int yylex(void);
extern int yylineno;
extern char *yytext;
extern int yyleng;
extern int lexical_error;
extern int yychar;

void yyerror(const char *mensagem);
%}

%define parse.error detailed
%expect 0

%token PROGRAMA LIGAR DESLIGAR ABRIR FECHAR PARAR AQUECER REGAR ESPERAR
%token REPETIR SE SENAO HUMIDADE ID_ESTUFA INTEIRO
%token MAIS MENOS VEZES
%token MENOR MENOR_IGUAL MAIOR MAIOR_IGUAL IGUAL DIFERENTE
%token ABRE_PAR FECHA_PAR ABRE_CHAVETA FECHA_CHAVETA VIRGULA PONTO_VIRG

%start ficheiro

%%

ficheiro:
    lista_programas
    ;

lista_programas:
    programa
  | lista_programas programa
    ;

programa:
    PROGRAMA ID_ESTUFA bloco
    ;

bloco:
    ABRE_CHAVETA lista_instrucoes FECHA_CHAVETA
    ;

lista_instrucoes:
    instrucao
  | lista_instrucoes instrucao
    ;

instrucao:
    comando
  | repeticao
  | condicional
    ;

comando:
    LIGAR ABRE_PAR ID_ESTUFA FECHA_PAR PONTO_VIRG
  | DESLIGAR ABRE_PAR FECHA_PAR PONTO_VIRG
  | ABRIR ABRE_PAR FECHA_PAR PONTO_VIRG
  | FECHAR ABRE_PAR FECHA_PAR PONTO_VIRG
  | PARAR ABRE_PAR FECHA_PAR PONTO_VIRG
  | AQUECER ABRE_PAR expressao FECHA_PAR PONTO_VIRG
  | REGAR ABRE_PAR expressao VIRGULA expressao FECHA_PAR PONTO_VIRG
  | ESPERAR ABRE_PAR expressao FECHA_PAR PONTO_VIRG
    ;

repeticao:
    REPETIR ABRE_PAR expressao FECHA_PAR bloco
    ;

condicional:
    SE ABRE_PAR condicao FECHA_PAR bloco opcional_senao
    ;

opcional_senao:
    %empty
  | SENAO bloco
    ;

condicao:
    HUMIDADE ABRE_PAR INTEIRO FECHA_PAR op_relacional expressao
    ;

op_relacional:
    MENOR
  | MENOR_IGUAL
  | MAIOR
  | MAIOR_IGUAL
  | IGUAL
  | DIFERENTE
    ;

expressao:
    expressao MAIS termo
  | expressao MENOS termo
  | termo
    ;

termo:
    termo VEZES fator
  | fator
    ;

fator:
    INTEIRO
  | ABRE_PAR expressao FECHA_PAR
    ;

%%

void yyerror(const char *mensagem)
{
    if (lexical_error)
        return;

    if (yychar == 0 || !yytext || yyleng == 0)
        fprintf(stderr, "Erro sintatico na linha %d: EOF: %s\n",
                yylineno, mensagem);
    else
        fprintf(stderr, "Erro sintatico na linha %d perto de '%s': %s\n",
                yylineno, yytext, mensagem);
}
