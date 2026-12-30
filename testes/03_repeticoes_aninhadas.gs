# Teste 03 - repeticoes aninhadas com 3 niveis (valido)
PROGRAMA EST-CD34 {
    LIGAR(EST-CD34);
    REPETIR(3) {
        ABRIR();
        REPETIR(2 * 2) {
            REGAR(5, 10);
            REPETIR(0) {
                ESPERAR(1);
            }
        }
        FECHAR();
    }
    PARAR();
}
