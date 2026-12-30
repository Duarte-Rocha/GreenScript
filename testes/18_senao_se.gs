# Teste 18 - erro sintatico: a forma SENAO SE nao e admitida
PROGRAMA EST-AB12 {
    SE (HUMIDADE(1) < 30) {
        ABRIR();
    } SENAO SE (HUMIDADE(1) > 70) {
        FECHAR();
    }
}
