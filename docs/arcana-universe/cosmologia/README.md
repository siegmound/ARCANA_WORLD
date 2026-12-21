# Cosmologia dei buchi neri · v0.3.74–v0.3.99

**Chiusura editoriale come CANDIDATE.** L’origine da un buco nero può essere sostenuta o contestata dai personaggi. Il narratore non ha una prova della discendenza.

[Decisione d’autore](CANON/375_Cosmologia.md) · [Registro dei limiti](CANON/376_Registro.md) · [Indice dei 74 capitoli](INDICE.md) · [Narrativa](../narrativa/README.md)

## Cosa sostiene la ricerca

| Domanda | Risposta | Riscontro |
|---|---|---|
| Si forma una regione intrappolata? | Sì, numericamente nel modello 5D a parete iniziale. La crescita del confine non misura l’espansione della materia. | [Superfici](CANON/371_Superfici.md) |
| Che cosa limita l’estensione? | La convergenza nulla e le ipotesi globali del teorema di Penrose. La sorte del centro resta aperta. | [Energia](CANON/372_Energia.md) e [topologia](CANON/373_Teoremi.md) |
| Un rimbalzo è possibile? | Nel controllo omogeneo chiuso 21 casi su 36 rimbalzano e tornano a contrarsi. Le due risoluzioni replicano gli stessi 36 casi. | [Controllo](CANON/374_Rimbalzo.md) |
| Nasce un universo figlio? | Manca una soluzione che colleghi il collasso alla fase espansiva con materia localizzata. | [Decisione](CANON/375_Cosmologia.md) |

![Superfici marginali in tempo armonico](EVIDENCE/BHC99/marginali.png)

## Consultazione e riproducibilità

I 1.553 file originali del ramo comprendono 74 capitoli, 224 file direttamente consultabili in EVIDENCE e 1.255 file di dati e figure in dati. Gli ZIP sono indipendenti. Quando ci sono più archivi per una versione occorrono tutti per ricostruirla. Il [manifest](origini.json) conserva i digest SHA-256 e identifica il pacchetto cumulativo di provenienza. La versione 99 include le tappe 97 e 98.

Da questa directory, con Python 3.10 o successivo, eseguire in una copia di lavoro pulita

```sh
python verifica.py
python verifica.py --estrai
python verifica.py
```

Il primo comando verifica direttamente gli archivi. Il secondo estrae solo i file mancanti dopo averne controllato il contenuto. Se trova differenze si arresta. Per i soli controlli finali basta la cartella già leggibile in Git.

```sh
cd EVIDENCE/BHC99
python replay.py
```

Il replay breve verifica i risultati e rigenera la figura. Per ripetere anche le simulazioni finali usare `python replay.py --full` in una copia di lavoro separata con Linux, Python 3.12, NumPy, pandas, SciPy, Matplotlib, g++ C++17, cinque processi e diversi GB liberi. Conservare BHC88 nella directory adiacente. I risultati rigenerati possono differire a livello binario. Il manifest verifica gli originali, mentre il replay applica tolleranze numeriche.
