CC = gcc
BISON = bison
FLEX = flex

.PHONY: all clean

all: greenscript

greenscript: src/parser.tab.c src/parser.tab.h src/lex.yy.c src/main.c
	$(CC) -Wall -Wextra -o $@ src/parser.tab.c src/lex.yy.c src/main.c

src/parser.tab.c src/parser.tab.h: src/parser.y
	$(BISON) -d -Wall -Wcounterexamples -o src/parser.tab.c src/parser.y

src/lex.yy.c: src/lexer.l src/parser.tab.h
	$(FLEX) -o src/lex.yy.c src/lexer.l

clean:
	rm -f greenscript src/parser.tab.c src/parser.tab.h src/lex.yy.c
