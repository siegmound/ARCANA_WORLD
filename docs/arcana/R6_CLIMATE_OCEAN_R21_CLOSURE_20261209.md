# ARCANA WorldSim R21 — conservazione climatica e integrazione oceanica

9 dicembre 2026, Europe/Rome. Baseline `c9388ac928a45d5f4cf468b02dc763cdcf26586a`. R20 riutilizzata dal manifest `fb45e4d0e041d61400c04e596d628eac7999e8a3b13b56de491d3c8d4fb8b3a2`. R21 completa una continuazione ExoPlaSim e il primo benchmark C1D_PAPA con NEMO 4.2.0 e XIOS2. Lo scope è esterno. Le prove negative di restart climatico e conservazione salina sono conservate.

## ExoPlaSim 3.4.2

L'anno R20 resta archiviato. R21 riusa l'eseguibile e i namelist verificati e legge il checkpoint nativo finale, SHA256 `37879e24517d131776fed82e6f164b251c2e451cc1c0f1491113997e9b29c440`. I 185 record coprono clock, semi, campi spettrali correnti e precedenti, ghiaccio, oceano e accumulatori. Il clock avanza da 23040 a 23360 in entrambe le configurazioni, a 2700 s per passo. Continuo 320 passi, segmentato 160+160. Al termine 146 record coincidono byte per byte e 39 superano il gate 10⁻¹⁰. Lo scarto relativo per il coefficiente spettrale `sp` è 1,664×10⁻², quello per `sq` è 9,465×10⁻³ e quello di temperatura dello strato misto è 1,761×10⁻⁵. Esito PASS di lettura e prosecuzione esterna. Esito FAIL di equivalenza continua/segmentata. La prova continua dura 7,61 s e osserva 58.312.704 byte PSS di picco.

Il fix NPZ cambia solo il suffisso rimosso da `integritycheck` da tre caratteri fissi all'estensione configurata. Nell'istanza isolata il codice upstream corretto passa il fallback sul file nativo reale e il controllo del file già presente. La prova convalida i nomi, le unità, l'ordine degli assi, i nodi Gaussiani T21 e le porte temporali dei due intervalli da cinque giorni. Campi e diagnostica sono archiviati come fixture tramite ProviderRegistry, ExperimentalProviderRun e HistoryStore. [API ExoPlaSim](https://exoplasim.readthedocs.io/en/latest/source/exoplasim.html) · [Pyburn](https://exoplasim.readthedocs.io/en/latest/postprocessor.html)

| Misura globale sui dieci giorni | Esito |
|---|---:|
| Variazione relativa del proxy di massa P/g meno vapore agli estremi | −2,631×10⁻⁶ |
| Netto TOA medio | +27,394 W/m² |
| Netto superficiale medio | +25,231 W/m² |
| Residuo di vapore più proxy di condensato contro E−P | +0,01852 kg/m² |
| Residuo del proxy strato misto più fusione di neve/ghiaccio | −1,336 W/m² |

Sono pubblicati stock di pressione, vapore, condensato diagnostico, acqua solida e calore dello strato misto agli estremi. Pyburn separa energia atmosferica interna sensibile, potenziale, cinetica e latente del vapore ai due istanti nativi 158/317, usando geopotenziale idrostatico medio fra le interfacce. La prima estrazione diagnostica rileva correttamente undici interfacce per i dieci strati. I codici energia upstream conservano i termini di processo campionati. Inventario liquido oceanico globale, presa in carico esatta dei condensati, dissipazione/correzioni numeriche integrate, termini prescritti e stato energetico completo ai due checkpoint restano insufficienti per una chiusura. Massa, acqua ed energia del sistema restano UNBOUNDED. Nessun equilibrio attribuito.

## XIOS2, NetCDF, NEMO 4.2.0

Il nuovo GitLab espone XIOS2, xios-2.5.x e xios-2.6.x. Fissato XIOS2 `1ccca372030752a0be38a09e9358085e9473b867`, CeCILL, con `xios_send_field` real32 e real64, varianti con e senza tile, provate con un coupon Fortran compilato e linkato. XIOS2 e NEMO condividono GCC/GFortran 11.4, OpenMPI 4.1.2, HDF5 OpenMPI, NetCDF-C 4.8.1 e NetCDF-Fortran 4.5.4. Nessuna build sul runtime principale. [Migrazione XIOS](https://nemo-ocean.discourse.group/t/how-to-get-xios2-and-xios3-library/1029) · [Installazione NEMO](https://user-guide-4-2-sites-ca96891ae836fc8a9ff058c84b8c89e58dd45239bb.nemo-ocean.io/install.html)

Il coupon C NetCDF parallelo a due rank scrive e rilegge [11,12]. Il primo binding Fortran compila uno stub per l'auto-detection CMake, pur esponendo i moduli. Il disassemblaggio e la chiamata `nf90_create_par` identificano la causa. R21 abilita `HAVE_PARALLEL` dopo la prova C e ripete il coupon Fortran con esito [11,12]. Le prime due build XIOS si fermano sull'estrazione FCM sotto proot e sulla dipendenza pure-Perl URI. Dopo l'estrazione privata e il binding URI 5.27, XIOS2 compila e linka in 121,45 s con picco PSS campionato 5,79 GB. Il commit NEMO `5cf0c3d61b751a102fe9de9c8ffe61a7216946cc` compila e linka in 76,86 s.

## Benchmark C1D_PAPA

Riutilizzato l'archivio PAPA v4.0 `63fd789d9e82e43af2a6b49a3eed823d287b2ae475e37a68961b10f89647a953`. I file 2010/2011 hanno cadenza di tre ore. Sono preservati timestamp, unità dichiarate, variabili prive di attributi e distinzione EOS80. La finestra stock del 15 giugno 2010 usa il calendario noleap, 240 passi da 360 s e un rank NEMO con un rank XIOS. La griglia ha 75 livelli, di cui 66 bagnati, con una colonna a 145°W e 50°N. Le quote native diagnosticano una superficie lineare con spessori fissi. [Configurazioni NEMO 4.2.0](https://forge.nemo-ocean.eu/nemo/nemo/-/tree/4.2.0/cfgs) · [Dataset PAPA](https://zenodo.org/records/3767939)

La prima esecuzione si arresta in XIOS su un campo maschera non definito. Il secondo tentativo completa i 240 passi e scrive i campi e il restart. Il filtro finale del wrapper restituisce 1 perché cercava una stringa assente. Viene mantenuto il suo codice di uscita. Il terzo run aggiunge i termini nativi `emp_x_sst` e `emp_x_sss` per l'audit salino, senza cambiare la fisica. Esce 0 e produce un restart identico byte per byte al secondo. Tempo 6,43 s, picco PSS campionato 112.632.832 byte. I campi a ogni passo sono conservati insieme ai prodotti giornalieri e al restart. Il primo tentativo di pubblicazione ha incontrato il symlink del binario risolvibile solo dentro proot. La nuova pubblicazione lega il binario effettivo e rilegge i due stati sperimentali.

| Bilancio sul giorno nativo | Residuo | Soglia R21 | Esito |
|---|---:|---:|---|
| Calore del tracciante, inclusa diluizione virtuale | −0,05539 W/m² | 1 W/m² | PASS nello scope |
| Acqua dolce equivalente da quota lineare | +5,941×10⁻⁵ kg/m² | 0,1 kg/m² | PASS nello scope |
| Salinità pratica integrata sullo spessore | +1,428×10⁻⁴ SP·m | 1×10⁻⁴ SP·m | FAIL |

Il residuo salino permane con il prodotto nativo al contorno. Restano da attribuire i termini esatti del discretizzato, incluso il contributo di tempo/filtro, prima di concludere sulla conservazione. Il run non qualifica un inventario oceanico ARCANA. GSW 3.6.23 produce un readout indipendente di SA, CT, temperatura in situ, pressione marina e densità sul profilo PAPA. Il modello nativo mantiene SP e temperatura potenziale EOS80. Sono riusate le 18 conversioni R19 e conservate le sei inversioni R16. GOTM rimane disponibile per un futuro benchmark verticale distinto. Il preflight NEMO è passato, quindi il fallback GOTM resta inattivo. [GOTM OWS Papa](https://gotm.net/cases/ows_papa/)

## T0, governance e orchestrazione

Nessuna nuova ratifica R14 o ASPECT manufactured è emersa nel branch scientifico e nel ledger consultati. R14 diretto resta preferenziale e candidato contabile 6/6. R13/R19 conserva FAIL. I circa 20,75 TW restano potenza globale candidata con proprietà, produzione volumetrica, confini e accumulo PRE governati separatamente. Nessun nuovo fit e nessuna allocazione.

La sensibilità delle maschere binarie riusa il remapping R20. Con maggioranza stretta il bias dell'area terrestre è +0,819% a T21 e −0,0371% a T42. Le aree subcella classificate diversamente sono 1,085×10¹³ e 5,537×10¹² m². L'errore locale conta anche quando il bias globale si compensa. La verifica del sorgente lega la scelta land/ocean a `dls` intorno a 0,5. Nessuna maschera definitiva selezionata. Stella/spettro e irradianza T0, specie e CO₂, umidità, temperature, salinità, ghiaccio e confini restano da ratificare. Sono documentate alternative di forcing stellare, speciamento e partizione degli stock. Le sei famiglie R20 restano congelate.

Il contratto temporale usa planning, HistoryStore, checkpoint, eventi e refinement esistenti. Separa passo interno, intervallo di scambio, ancoraggio, checkpoint, finestra di raffinamento e invalidazione causale. Definisce trigger di geometria/batimetria, composizione/forzante, flussi, eventi e risposte ecologiche, con memoria e isteresi. Nessuna interpolazione attraverso eventi o transizioni prive di legge. Le tre proiezioni illustrative di 12, 300 e 4.800 anni di modello usano solo 218,19 s/anno T21 su un core. Danno circa 0,73 h, 18,18 h e 290,92 h e 0,72, 17,91 e 286,51 GB di output grezzo regolare, con costi integrati e scala T42/MPI sconosciuti. Nessuna cadenza produttiva è stata scelta.

Per Deep, il dossier separa la gravità esterna già legata, le proprietà termomeccaniche locali ammissibili per comparatore proprio e i blocker di fase, partizione, trasporto, densità interna e reologia. Nessuna nuova ricerca Song, Chen, Wei o K14-Zhai. Core efficace inattivo. Nessuna esecuzione ASPECT nativa né ripetizione del coupon R20. G49-E resta sui soli operatori ratificati, sette configurazioni FGMRES pure e una correzione ibrida acquisita. MINRES/BoomerAMG resta non qualificato.

`CANON_R_G_SCOPE=PASS`, `T0-R-D=CLOSED_1_OF_8`, BIOME4 storico 0/12. Preservati A_FULL_MANTLE_ADAPTIVE, P1-B differenziato, P2, P3, Newtoniano, Earth-like Twin Planet, Orchestrator-First, canon v0.3.73, SOURCE, G15-R, D024/D025. Zero M01, integrazioni radiali, spin-up fisico ARCANA, solve fisici globali, restart fisici, allocazioni, traiettorie regionali, produzione BIOME4 e avanzamenti WORLD_HISTORY.

[Receipt](../../experiments/r6_t0_r21/receipt.json) · [Ripristino](../../experiments/r6_t0_r21/RESTORE.md)
