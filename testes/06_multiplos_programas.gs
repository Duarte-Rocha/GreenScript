# Teste 06 - multiplos programas no mesmo ficheiro (valido)
PROGRAMA EST-AA01 {
    LIGAR(EST-AA01);
    AQUECER(25);
}
PROGRAMA EST-BB02 {
    LIGAR(EST-BB02);
    REPETIR(2) { REGAR(1, 5); }
}

# comentario entre programas
PROGRAMA EST-CC03 { DESLIGAR(); }
