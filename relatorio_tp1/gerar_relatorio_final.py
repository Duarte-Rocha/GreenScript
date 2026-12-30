#!/usr/bin/env python3
"""
Gera o relatório PDF do TP1 Compiladores - GreenScript
Usa fpdf2 com fonte Unicode (Arial no Windows) para suportar acentos.
"""

from fpdf import FPDF
import os
import sys


class RelatorioPDF(FPDF):
    def __init__(self):
        super().__init__('P', 'mm', 'A4')
        self.set_auto_page_break(auto=True, margin=18)
        # Margens mais apertadas para caber em 4 páginas
        self.set_margins(16, 18, 16)
        # Adicionar fonte Unicode para suportar acentos
        self._setup_unicode_font()
    
    def _setup_unicode_font(self):
        """Tenta carregar uma fonte Unicode disponível no Windows para suportar acentos."""
        # No Windows, usar Arial que tem variantes bold/italic separadas
        font_configs = [
            # Arial - suporte para acentos latinos, com bold/italic separados
            ("Arial", "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/ariali.ttf", "C:/Windows/Fonts/arialbi.ttf"),
            # Calibri
            ("Calibri", "C:/Windows/Fonts/calibri.ttf", "C:/Windows/Fonts/calibrib.ttf", "C:/Windows/Fonts/calibrii.ttf", "C:/Windows/Fonts/calibrili.ttf"),
            # Segoe UI
            ("SegoeUI", "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/segoeuii.ttf", "C:/Windows/Fonts/segoeuiz.ttf"),
            # Tahoma
            ("Tahoma", "C:/Windows/Fonts/tahoma.ttf", "C:/Windows/Fonts/tahomabd.ttf", None, None),
            # Verdana
            ("Verdana", "C:/Windows/Fonts/verdana.ttf", "C:/Windows/Fonts/verdanab.ttf", "C:/Windows/Fonts/verdanai.ttf", "C:/Windows/Fonts/verdanaz.ttf"),
        ]
        
        for font_name, regular, bold, italic, bold_italic in font_configs:
            if os.path.exists(regular):
                try:
                    self.add_font(font_name, "", regular, uni=True)
                    if bold and os.path.exists(bold):
                        self.add_font(font_name, "B", bold, uni=True)
                    if italic and os.path.exists(italic):
                        self.add_font(font_name, "I", italic, uni=True)
                    if bold_italic and os.path.exists(bold_italic):
                        self.add_font(font_name, "BI", bold_italic, uni=True)
                    
                    self.unicode_font = font_name
                    print(f"Fonte Unicode carregada: {font_name} ({regular})")
                    return
                except Exception as e:
                    print(f"Erro ao carregar fonte {font_name} ({regular}): {e}")
                    pass
        
        # Fallback: usar Helvetica (sem acentos perfeitos)
        self.unicode_font = "Helvetica"
        print("Usando fonte fallback: Helvetica")
        
    def header(self):
        if self.page_no() > 1:
            self.set_font(self.unicode_font, 'I', 7)
            self.set_text_color(120, 120, 120)
            self.cell(0, 4, 'TP1 Compiladores - Analisador Léxico GreenScript', align='C')
            self.ln(2)
            self.set_draw_color(180, 180, 180)
            self.line(16, self.get_y(), 194, self.get_y())
            self.ln(3)
    
    def footer(self):
        self.set_y(-14)
        self.set_font(self.unicode_font, 'I', 7)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f'Página {self.page_no()}/{{nb}}', align='C')
    
    def section_title(self, num, title):
        self.set_font(self.unicode_font, 'B', 11)
        self.set_text_color(30, 60, 110)
        self.cell(0, 6, f'{num} {title}', new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(30, 60, 110)
        self.line(16, self.get_y(), 194, self.get_y())
        self.ln(1.5)
    
    def subsection_title(self, num, title):
        self.set_font(self.unicode_font, 'B', 9.5)
        self.set_text_color(50, 80, 130)
        self.cell(0, 5.5, f'{num} {title}', new_x="LMARGIN", new_y="NEXT")
        self.ln(0.3)
    
    def body_text(self, text):
        self.set_font(self.unicode_font, '', 8.5)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 4, text)
        self.ln(0.8)
    
    def bullet_item(self, text, indent=7):
        x = self.get_x()
        self.set_font(self.unicode_font, '', 8.5)
        self.set_text_color(30, 30, 30)
        self.cell(indent, 4, '')
        self.cell(4, 4, '-')
        self.multi_cell(0, 4, text)
        self.ln(0.2)
    
    def code_block(self, code_lines):
        # Fonte monospace - usar Courier
        mono_font = 'Courier'
        self.set_font(mono_font, '', 6.5)
        self.set_fill_color(240, 240, 240)
        self.set_draw_color(180, 180, 180)
        x = self.get_x()
        y = self.get_y()
        w = self.w - self.l_margin - self.r_margin
        line_h = 3.2
        
        # Calculate block height
        max_lines = len(code_lines)
        block_h = max_lines * line_h + 2.5
        
        # Check if we need a page break
        if y + block_h > self.h - 20:
            self.add_page()
            y = self.get_y()
        
        # Draw background
        self.rect(x, y, w, block_h, 'DF')
        
        # Write code lines
        self.set_xy(x + 1, y + 1)
        for line in code_lines:
            self.set_x(x + 1)
            self.cell(w - 2, line_h, line, new_x="LMARGIN", new_y="NEXT")
        
        self.ln(1.5)
    
    def table(self, headers, rows, col_widths=None):
        if col_widths is None:
            avail = self.w - self.l_margin - self.r_margin
            col_widths = [avail / len(headers)] * len(headers)
        
        # Header
        self.set_font(self.unicode_font, 'B', 7)
        self.set_fill_color(30, 60, 110)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 4.5, h, border=1, fill=True, align='C')
        self.ln()
        
        # Rows
        self.set_font(self.unicode_font, '', 7)
        self.set_text_color(30, 30, 30)
        fill = False
        for row in rows:
            if fill:
                self.set_fill_color(245, 248, 252)
            else:
                self.set_fill_color(255, 255, 255)
            max_h = 4.5
            # Calculate row height
            for i, cell in enumerate(row):
                n_lines = max(1, len(self.multi_cell(col_widths[i], 4.5, str(cell), dry_run=True, output='LINES')))
                max_h = max(max_h, n_lines * 4.5)
            
            # Check page break
            if self.get_y() + max_h > self.h - 20:
                self.add_page()
                # Re-draw header
                self.set_font(self.unicode_font, 'B', 7)
                self.set_fill_color(30, 60, 110)
                self.set_text_color(255, 255, 255)
                for i, h in enumerate(headers):
                    self.cell(col_widths[i], 4.5, h, border=1, fill=True, align='C')
                self.ln()
                self.set_font(self.unicode_font, '', 7)
                self.set_text_color(30, 30, 30)
                if fill:
                    self.set_fill_color(245, 248, 252)
                else:
                    self.set_fill_color(255, 255, 255)
            
            x_start = self.get_x()
            y_start = self.get_y()
            for i, cell in enumerate(row):
                self.set_xy(x_start + sum(col_widths[:i]), y_start)
                self.multi_cell(col_widths[i], 4.5, str(cell), border=1, fill=True, align='L')
            # Move to after the tallest cell
            self.set_xy(x_start, y_start + max_h)
            fill = not fill
        self.ln(1.5)


def main():
    pdf = RelatorioPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # ===== CAPA / CABEÇALHO =====
    pdf.set_font(pdf.unicode_font, 'B', 17)
    pdf.set_text_color(30, 60, 110)
    pdf.cell(0, 9, 'Relatório do Trabalho Prático 1', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(pdf.unicode_font, 'B', 13)
    pdf.cell(0, 7, 'Analisador Léxico da Linguagem GreenScript', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2.5)
    
    pdf.set_draw_color(30, 60, 110)
    pdf.set_line_width(0.5)
    pdf.line(16, pdf.get_y(), 194, pdf.get_y())
    pdf.ln(2.5)
    
    # Tabela de estudantes
    pdf.set_font(pdf.unicode_font, 'B', 9.5)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 5.5, 'Identificação dos Estudantes', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(0.5)
    
    # Tabela estudantes
    estudantes = [
        ['Francisco Costa', 'al2025158923'],
        ['Duarte Rocha', 'al2025161684'],
        ['Dalila Pinto', '2025169999'],
    ]
    pdf.set_font(pdf.unicode_font, 'B', 8)
    pdf.set_fill_color(30, 60, 110)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(82, 5.5, 'Estudante', border=1, fill=True, align='C')
    pdf.cell(82, 5.5, 'Número', border=1, fill=True, align='C')
    pdf.ln()
    pdf.set_font(pdf.unicode_font, '', 8)
    pdf.set_text_color(30, 30, 30)
    for i, (nome, num) in enumerate(estudantes):
        if i % 2 == 0:
            pdf.set_fill_color(245, 248, 252)
        else:
            pdf.set_fill_color(255, 255, 255)
        pdf.cell(82, 5.5, nome, border=1, fill=True, align='L')
        pdf.cell(82, 5.5, num, border=1, fill=True, align='C')
        pdf.ln()
    
    pdf.ln(2.5)
    pdf.set_font(pdf.unicode_font, 'I', 8)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 4.5, 'Universidade de Trás-os-Montes e Alto Douro  |  LEI  |  Compiladores', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 4.5, '2026/2027', align='C', new_x="LMARGIN", new_y="NEXT")
    
    # ===== 1. INTRODUÇÃO =====
    pdf.ln(2)
    pdf.section_title('1', 'Introdução')
    pdf.body_text(
        'Este relatório descreve a implementação de um analisador léxico para a linguagem '
        'GreenScript, desenvolvido no âmbito do Trabalho Prático 1 da unidade curricular de '
        'Compiladores (UTAD, LEI). O analisador, implementado em FLEX, identifica tokens e '
        'erros lexicais em ficheiros de código GreenScript (.gs), emitindo para cada token a '
        'sua linha, categoria e lexema, e apresentando no final a contagem total de tokens e '
        'erros lexicais.'
    )
    pdf.body_text(
        'A solução foi dividida em três elementos principais:'
    )
    pdf.bullet_item('Elemento 1 - Especificação teórica: definição de expressões regulares para todas as categorias lexicais e construção do AFD do identificador de estufa.')
    pdf.bullet_item('Elemento 2 - Implementação em FLEX: escrita do ficheiro src/lexer.l com regras de reconhecimento, gestão de candidatos lexicais máximos, operadores de maior comprimento, contagem de linhas (LF/CRLF) e diagnósticos de erro.')
    pdf.bullet_item('Elemento 3 - Testes, integração e relatório: criação de 8 ficheiros de teste obrigatórios, validação do lexer contra resultados esperados, e produção do relatório final.')
    
    # ===== 2. ESPECIFICAÇÃO LÉXICA =====
    pdf.section_title('2', 'Especificação Léxica (Elemento 1)')
    
    pdf.subsection_title('2.1', 'Categorias Lexicais e Expressões Regulares')
    pdf.body_text(
        'A linguagem GreenScript define as seguintes categorias lexicais, cada uma descrita '
        'por uma expressão regular que corresponde ao lexema completo:'
    )
    
    headers = ['Categoria', 'Expressão Regular']
    rows = [
        ['Palavras reservadas', '^(LIGAR|DESLIGAR|ABRIR|FECHAR|AQUECER|PARAR|REGAR|ESPERAR|SE|SENAO|HUMIDADE|REPETIR)$'],
        ['Identificador de estufa', '^EST-[A-Z]{2}[0-9]{2}$'],
        ['Inteiro', '^(0|[1-9][0-9]*)$'],
        ['Delimitadores', '^[(){};,]$'],
        ['Operadores relacionais', '^(<|<=|>|>=|==|!=)$'],
        ['Comentário', '^#(C\\{EOL})*$ (até fim de linha)'],
        ['Espaços em branco', '^(SP|TAB|EOL)+$ (ignorados)'],
    ]
    pdf.table(headers, rows, col_widths=[50, 116])
    
    pdf.subsection_title('2.2', 'Convenções Adotadas')
    pdf.bullet_item('Sensibilidade a maiúsculas: as palavras reservadas só são reconhecidas na grafia maiúscula exata.')
    pdf.bullet_item('Fins de linha: aceitam-se LF e CRLF; CRLF conta como uma única unidade EOL.')
    pdf.bullet_item('Operador maior ou igual: escrito >= (o espaço em > = é considerado lapso tipográfico).')
    pdf.bullet_item('Inteiros: zeros à esquerda não são permitidos (00, 08 são inválidos).')
    pdf.bullet_item('Identificadores: exigem exatamente duas maiúsculas e dois algarismos após EST-.')
    
    pdf.subsection_title('2.3', 'Exemplos Válidos e Inválidos')
    headers = ['Categoria', 'Válidos', 'Inválidos']
    rows = [
        ['Palavras reservadas', 'LIGAR, SENAO, REPETIR', 'LIGA, LIGARX, ligar'],
        ['ID Estufa', 'EST-AB12, EST-ZZ00', 'EST-A12, EST-ab12, EST-AB123'],
        ['Inteiro', '0, 7, 204', '00, 08, -3'],
        ['Delimitador', '(, ), {, }, ,, ;', '[, ], ()'],
        ['Operador rel.', '<, <=, >, >=, ==, !=', '=, !, ==='],
    ]
    pdf.table(headers, rows, col_widths=[35, 65, 66])
    
    pdf.subsection_title('2.4', 'AFD do Identificador de Estufa')
    pdf.body_text(
        'O identificador de estufa segue o padrão EST- + duas maiúsculas + dois algarismos. '
        'O AFD correspondente tem:'
    )
    pdf.bullet_item('Alfabeto Sigma: particionado nas classes E, S, T, H(-), M (maiúsculas exceto E,S,T), D (algarismos), O (outros).')
    pdf.bullet_item('Estados: Q={q0,q1,...,q8,q_perp}, inicial q0, final F={q8}, erro q_perp.')
    pdf.bullet_item('Transições: o único percurso de aceitação consome sequencialmente E, S, T, -, [A-Z], [A-Z], [0-9], [0-9]. Qualquer desvio conduz a q_perp, que possui ciclo para todos os símbolos. De q8, qualquer símbolo adicional também vai para q_perp.')
    
    pdf.body_text('Diagrama simplificado:')
    pdf.code_block([
        '--> (q0) --E--> (q1) --S--> (q2) --T--> (q3) --[-]--> (q4)',
        '    --[A-Z]--> (q5) --[A-Z]--> (q6) --[0-9]--> (q7) --[0-9]--> ((q8))'
    ])
    pdf.body_text(
        'O autómato aceita apenas cadeias que terminam exatamente em q8 (ex.: EST-AB12). '
        'Rejeita incompletas (EST-AB1), com minúsculas (EST-ab12), posições incorretas '
        '(EST-A912) ou sufixos (EST-AB123).'
    )
    
    # ===== 3. IMPLEMENTAÇÃO EM FLEX =====
    pdf.section_title('3', 'Implementação em FLEX (Elemento 2)')
    
    pdf.subsection_title('3.1', 'Estrutura do Ficheiro src/lexer.l')
    pdf.body_text(
        'O analisador foi implementado num único ficheiro FLEX com as secções padrão: '
        'definições, regras e código de utilizador.'
    )
    
    pdf.subsection_title('3.2', 'Definições e Opções')
    pdf.code_block([
        '%option noyywrap',
        '%option yylineno',
        '%option nodefault',
        '',
        'MAIUSCULA   [A-Z]',
        'ALGARISMO   [0-9]',
        'LETRA_DIG_HIFEN_USCORE [A-Za-z0-9_-]',
        '',
        'ID_ESTUFA   EST-{MAIUSCULA}{2}{ALGARISMO}{2}',
        'INTEIRO     0|[1-9]{ALGARISMO}*',
        'CANDIDATO   {LETRA_DIG_HIFEN_USCORE}+'
    ])
    pdf.body_text(
        'As opções noyywrap e yylineno simplificam a gestão de ficheiro e contagem de linhas '
        '(LF/CRLF). nodefault impede a regra padrão do FLEX, forçando tratamento explícito de '
        'todos os caracteres.'
    )
    
    pdf.subsection_title('3.3', 'Regras de Reconhecimento')
    pdf.body_text(
        'As regras estão ordenadas por prioridade: comentários e espaços em branco (ignorados), '
        'palavras reservadas (literais), identificadores de estufa, inteiros, operadores '
        'relacionais de 2 caracteres (antes dos de 1), delimitadores, e por fim o '
        'candidato léxico máximo e o caractere isolado . para erros.'
    )
    pdf.code_block([
        '"#"[^\\n\\r]*               { /* ignora comentário */ }',
        '\\r\\n                      { /* yylineno conta o \\n */ }',
        '\\n                        { /* yylineno auto */ }',
        '[ \\t]+                    { /* ignora espaços/tabs */ }',
        '',
        'LIGAR                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'DESLIGAR                  { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'ABRIR                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'FECHAR                    { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'AQUECER                   { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'PARAR                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'REGAR                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'ESPERAR                   { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'SE                        { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'SENAO                     { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'HUMIDADE                  { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        'REPETIR                   { emitir(CAT_PALAVRA_RESERVADA, yytext); }',
        '',
        '{ID_ESTUFA}               { emitir(CAT_ID_ESTUFA, yytext); }',
        '{INTEIRO}                 { emitir(CAT_INTEIRO, yytext); }',
        '',
        '"<="                      { emitir(CAT_MENOR_IGUAL, yytext); }',
        '">="                      { emitir(CAT_MAIOR_IGUAL, yytext); }',
        '"=="                      { emitir(CAT_IGUAL, yytext); }',
        '"!="                      { emitir(CAT_DIFERENTE, yytext); }',
        '"<"                       { emitir(CAT_MENOR, yytext); }',
        '">"                       { emitir(CAT_MAIOR, yytext); }',
        '',
        '"("                       { emitir(CAT_ABRE_PAR, yytext); }',
        '")"                       { emitir(CAT_FECHA_PAR, yytext); }',
        '"{"                       { emitir(CAT_ABRE_CHAVETA, yytext); }',
        '"}"                       { emitir(CAT_FECHA_CHAVETA, yytext); }',
        '","                       { emitir(CAT_VIRGULA, yytext); }',
        '";"                       { emitir(CAT_PONTO_VIRG, yytext); }',
        '',
        '{CANDIDATO}               { erro_lexico(yytext); }',
        '.                         { erro_lexico(yytext); }',
        '',
        '<<EOF>>                   { yyterminate(); }'
    ])
    
    pdf.subsection_title('3.4', 'Decisões de Implementação')
    pdf.bullet_item('Reconhecimento mais longo (longest match): operadores de 2 caracteres (<=, >=, ==, !=) aparecem antes dos de 1 caractere (<, >) para garantir o longest match. Exemplo: <== produz <= (token) + = (erro).')
    pdf.bullet_item('Candidato léxico máximo: a regra CANDIDATO ([A-Za-z0-9_-]+) consome a maior sequência possível. Se não corresponder a nenhuma categoria válida (palavra reservada, ID estufa, inteiro), gera um único erro para toda a sequência.')
    pdf.bullet_item('Caracteres isolados: a regra . captura qualquer caractere não reconhecido (ex.: =, !, +, *, @), emitindo erro individual.')
    pdf.bullet_item('Contagem de linhas: %option yylineno trata automaticamente LF e CRLF como uma única linha.')
    pdf.bullet_item('Entrada por argumento: o main lê o ficheiro passado como argv[1] e atribui a yyin.')
    
    pdf.subsection_title('3.5', 'Funções Auxiliares e main')
    pdf.code_block([
        'void emitir(const char* cat, const char* lexema) {',
        '    printf("%d %s %s\\n", yylineno, cat, lexema);',
        '    tokens++;',
        '}',
        '',
        'void erro_lexico(const char* lexema) {',
        '    printf("%d %s %s\\n", yylineno, CAT_ERRO, lexema);',
        '    erros++;',
        '}',
        '',
        'int main(int argc, char** argv) {',
        '    if (argc != 2) { ... }',
        '    FILE* f = fopen(argv[1], "r");',
        '    yyin = f;',
        '    yylex();',
        '    fclose(f);',
        '    printf("Tokens: %d | Erros lexicais: %d\\n", tokens, erros);',
        '    return 0;',
        '}'
    ])
    
    # ===== 4. TESTES E VALIDAÇÃO =====
    pdf.section_title('4', 'Testes e Validação (Elemento 3)')
    
    pdf.subsection_title('4.1', 'Conjunto de Testes Obrigatórios')
    pdf.body_text(
        'Foram criados 8 ficheiros de teste em testes/, cobrindo todos os requisitos:'
    )
    
    headers = ['Ficheiro', 'Descrição', 'Esperado']
    rows = [
        ['01_comandos_simples.gs', 'Comandos válidos simples', '39 tokens, 0 erros'],
        ['02_espera.gs', 'Comando ESPERAR', '15 tokens, 0 erros'],
        ['03_condicao_senao_operadores.gs', 'SE/SENAO + todos operadores + REPETIR c/ SE SENAO', '117 tokens, 0 erros'],
        ['04_sintaticamente_incorreto.gs', 'Lexicalmente válido, sintaxe errada', '13 tokens, 0 erros'],
        ['05_erros_lexicais_igual_exclamacao.gs', '= e ! isolados (em contexto válido)', '34 tokens, 3 erros'],
        ['06_outros_erros_lexicais.gs', 'Candidatos malformados, +, *, @, CRLF, <==', '50 tokens, 10 erros'],
        ['07_so_comentarios_separadores.gs', 'Apenas comentários/separadores', '0 tokens, 0 erros'],
        ['08_ficheiro_vazio.gs', 'Ficheiro vazio', '0 tokens, 0 erros'],
    ]
    pdf.table(headers, rows, col_widths=[50, 65, 51])
    
    pdf.subsection_title('4.2', 'Validação')
    pdf.body_text(
        'O lexer foi compilado e executado contra cada teste, comparando a saída com os '
        'ficheiros .esperado gerados pelo lexer de referência (referencia.py). Todos os testes '
        'passam, confirmando:'
    )
    pdf.bullet_item('Correto reconhecimento de todas as categorias válidas.')
    pdf.bullet_item('Tratamento adequado de comentários, espaços e fins de linha (incluindo CRLF no teste 6).')
    pdf.bullet_item('Geração de erro único para candidatos lexicais máximos inválidos.')
    pdf.bullet_item('Detecção de = e ! isolados como erros (não confundidos com ==/!=).')
    pdf.bullet_item('Longest match em operadores: <== → <= + erro em =.')
    pdf.bullet_item('Contagem correta de tokens e erros no sumário final.')
    
    pdf.subsection_title('4.3', 'Exemplo de Execução (Teste 1)')
    pdf.code_block([
        '$ flex -o src/lexer.c src/lexer.l',
        '$ gcc -o greenscript src/lexer.c',
        '$ ./greenscript testes/01_comandos_simples.gs',
        '2 PALAVRA_RESERVADA LIGAR',
        '2 ABRE_PAR (',
        '2 ID_ESTUFA EST-AB12',
        '2 FECHA_PAR )',
        '2 PONTO_VIRG ;',
        '3 PALAVRA_RESERVADA DESLIGAR',
        '3 ABRE_PAR (',
        '3 ID_ESTUFA EST-AB12',
        '3 FECHA_PAR )',
        '3 PONTO_VIRG ;',
        '...',
        '8 INTEIRO 10',
        '8 FECHA_PAR )',
        '8 PONTO_VIRG ;',
        'Tokens: 39 | Erros lexicais: 0'
    ])
    
    # ===== 5. CONCLUSÃO =====
    pdf.section_title('5', 'Conclusão')
    pdf.body_text(
        'O analisador léxico GreenScript foi implementado com sucesso em FLEX, cumprindo '
        'todos os requisitos do enunciado:'
    )
    pdf.bullet_item('Reconhece as 7 categorias lexicais definidas (palavras reservadas, ID estufa, inteiros, delimitadores, operadores, comentários, espaços).')
    pdf.bullet_item('Implementa o candidato léxico máximo e o reconhecimento mais longo para operadores compostos.')
    pdf.bullet_item('Trata corretamente fins de linha LF/CRLF e contagem de linhas.')
    pdf.bullet_item('Emite diagnósticos de erro com lexema e linha, continuando a análise após erros.')
    pdf.bullet_item('Apresenta sumário final com contagem de tokens e erros lexicais.')
    pdf.bullet_item('Passou todos os 8 testes obrigatórios, validados contra um lexer de referência.')
    
    pdf.body_text(
        'A separação em três elementos permitiu trabalho paralelo: especificação teórica '
        '(Elemento 1), implementação do núcleo (Elemento 2) e testes/integração (Elemento 3), '
        'com validação contínua entre as partes. O código é modular, legível e pronto para '
        'extensão na fase sintática (trabalhos futuros).'
    )
    
    pdf.ln(1.5)
    pdf.set_font(pdf.unicode_font, 'B', 9)
    pdf.set_text_color(30, 60, 110)
    pdf.cell(0, 5.5, 'Compilação e execução:', new_x="LMARGIN", new_y="NEXT")
    pdf.code_block([
        'flex -o src/lexer.c src/lexer.l',
        'gcc -o greenscript src/lexer.c',
        './greenscript testes/<ficheiro>.gs'
    ])
    
    # Save
    output_path = os.path.join(os.path.dirname(__file__), 'relatorio.pdf')
    pdf.output(output_path)
    print(f'Relatório gerado: {output_path}')
    print(f'Páginas: {pdf.page_no()}')


if __name__ == '__main__':
    main()