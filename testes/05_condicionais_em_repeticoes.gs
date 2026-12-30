# Teste 05 - condicionais aninhadas dentro de repeticoes (valido)
# O SENAO interno pertence ao SE interno; o externo ao SE externo.
PROGRAMA EST-GH78 {
    REPETIR(5) {
        SE (HUMIDADE(1) < 30) {
            SE (HUMIDADE(2) > 70) {
                ABRIR();
            } SENAO {
                FECHAR();
            }
        } SENAO {
            REPETIR(2) {
                SE (HUMIDADE(3) == 40) { REGAR(3, 2 * 5); }
                ESPERAR(30);
            }
        }
    }
}
