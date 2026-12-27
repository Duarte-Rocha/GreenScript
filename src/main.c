#include <stdio.h>
#include <stdlib.h>

extern FILE *yyin;
extern int yyparse(void);
extern int yylineno;

extern int lexical_error;

int main(int argc, char **argv)
{
    FILE *ficheiro;

    if (argc != 2) {
        fprintf(stderr, "Uso: %s <ficheiro.gs>\n", argv[0]);
        return 1;
    }

    ficheiro = fopen(argv[1], "r");
    if (!ficheiro) {
        perror("Erro ao abrir ficheiro");
        return 1;
    }

    yyin = ficheiro;
    yylineno = 1;

    {
        int resultado = yyparse();
        if (resultado == 0 && !lexical_error) {
            printf("Análise concluída: ficheiro lexical e sintaticamente válido\n");
            fclose(ficheiro);
            return 0;
        }
    }

    printf("Ficheiro inválido\n");
    fclose(ficheiro);
    return 1;
}
