# Teste 02 - expressoes, espera e separadores variados (valido)
# Cobre: 10-2 sem espacos, 8-3-1, precedencia, parenteses,
# valores nao avaliados (AQUECER(1000), ESPERAR(0-5)) e tabulacoes.
PROGRAMA EST-ZZ00 {
	LIGAR(EST-ZZ00);      # comentario no fim da linha
    AQUECER(20);
    AQUECER(10-2);
    ESPERAR(8-3-1);
    ESPERAR(2 + 3 * 4);
    ESPERAR(2*3+4);
    REGAR((2 + 3) * 4, 15);
    REGAR(((1)), 0);
    AQUECER(1000);
    ESPERAR(0-5);


	DESLIGAR();
}
