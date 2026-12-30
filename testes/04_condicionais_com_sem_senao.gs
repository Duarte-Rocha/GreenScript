# Teste 04 - condicionais com e sem SENAO, os seis operadores relacionais (valido)
PROGRAMA EST-EF56 {
    SE (HUMIDADE(1) < 30) {
        REGAR(1, 10);
    } SENAO {
        ESPERAR(60);
    }
    SE (HUMIDADE(2)<=30) { ABRIR(); }
    SE (HUMIDADE(3) > 70) { FECHAR(); }
    SE (HUMIDADE(4) >= 70) {
        FECHAR();
    }
    SENAO {
        ABRIR();
    }
    SE (HUMIDADE(5) == 50 + 5) { ESPERAR(10); }
    SE (HUMIDADE(6) != 10-2) { PARAR(); }
}
