# ARCANA WorldSim R20 — stato iniziale e qualifica climatica

9 dicembre 2026, Europe/Rome. Campagna avviata su FAIR dal commit `a82e547bb36fbcb95fe2c92a588da8471a6370a1`. Il percorso diretto R14 chiude il bilancio isotopico candidato in sei dossier. ExoPlaSim ha prodotto un anno esterno su griglia T21 e i campi mensili sono interrogabili in HistoryStore. NEMO Ocean 4.2.0 resta bloccato sulla toolchain XIOS. La correzione ibrida del caso 496 celle su un rank supera l'audit con i limiti originali. Il coupon ASPECT compila e linka.

## Inventari e PRE

L'audit lega il dossier isotopico R14 al manifest originario `aadf3bb797d4ef9af72685f0bbbdcffd8fada4e737e6c68db11362c36bd3b8a8`, al digest di `isotope.json` `5b5d3ad5b8c4d65debbcfde6eed2b0b68da6b4b86ad28d278e6273c3c3e02dd0` e al commit LFS `9c2619809da8cf8dd10c2378bde32deeb31ee5a1`. Verifica elementi per proprietario, masse dei serbatoi, supporto geografico R11/R12, acqua e soluti GSW, frazioni atomiche, prodotti figli e potenze.

| Percorso | Esito |
|---|---|
| R13/R19, retrodatazione da un riferimento successivo | FAIL, U +3,446102586% e Th +1,045144649% |
| R14, allocazione isotopica diretta allo stesso T0 degli elementi | 6/6 PASS candidati, zero nuovi fit |

Il percorso diretto è il candidato preferenziale per un pianeta Earth-like indipendente. Le misure CIAAW di materiali terrestri moderni sono prior candidate. La potenza efficace di catena è circa 20,75 TW in ciascun dossier, con ripartizione per proprietario distinta. Gli stock figli iniziali, il disequilibrio, la ritenzione e il trasporto restano UNKNOWN. Il calore efficace U238 include già gli intermedi. PRE conserva in modo esplicito produzione negli strati, flussi ai confini e residui di accumulo dei coupon R13. Qualunque adozione R14 richiede una sostituzione con supporto, proprietà e bilancio dichiarati. Le potenze globali e i flussi PRE al contorno hanno unità e ruoli distinti.

## ExoPlaSim 3.4.2

Sorgente GPL-2.0 verificato con SHA256 `fae502a92f5997ffd18b0bb85b9f0f0677857c62c5d1293f605c9799026f64c2`. Build Fortran GCC e moduli FFT locali. Aquaplanet esterno T21, 10 livelli, un core, avvio nativo freddo, orbita circolare a obliquità zero, 1361 W/m², oceano a strato misto 50 m e ghiaccio marino. Configurazione effettiva nei namelist. Il raggio nativo del coupon è 6.371.220 m. Il modello registra l'anno relativo sotto l'etichetta interna 0002. Passo 45 minuti, 72 intervalli nativi di cinque giorni, dodici mesi di 30 giorni. La configurazione iniziale indicava 12 come numero di output nativi attesi. Il postprocessor riconcilia la frequenza effettiva dei 72 intervalli senza ripetere l'anno.

L'eseguibile ha registrato dodici fine mese, il checkpoint finale e circa 217 s di tempo CPU. Il wrapper è uscito 1 dopo l'anno, quando `integritycheck` ha cercato il basename con un punto in più nel fallback NPZ. Il supervisore ha misurato 218,19 s di parete e 122.825.728 byte PSS di picco campionato. Il primo adapter ha evidenziato l'assenza del vento a 10 m. I campi pubblicati usano il vento al livello sigma nativo inferiore 0,9833, ricostruito da Pyburn. La prima serializzazione del report di lineage è fallita dopo la pubblicazione. Il report è stato ricostruito interrogando lo stesso stato, senza ripetere l'adapter o la simulazione.

Il run di elaborazione riusa `ExperimentalProviderRun`, `ProviderRegistry` e `HistoryStore`. Esporta 19 campi su 2.048 celle con dodici valori ciascuna, unità e provenienza. La temperatura della superficie è distinta da quella a 2 m. I flussi radiativi sono in W/m². Precipitazione, evaporazione e runoff integrano i rate sul calendario effettivo. Stato `FIXTURE_ONLY`, ID `r6state_795116cd2a46ac9e9064a4caad7db845779cb9874266463670ee5267bc45da29`. [API ExoPlaSim](https://exoplasim.readthedocs.io/en/latest/source/exoplasim.html) · [Pyburn](https://exoplasim.readthedocs.io/en/latest/postprocessor.html)

| Diagnostica media globale | Risultato |
|---|---:|
| Variazione relativa picco-picco del proxy di massa P/g | 2,533×10⁻⁵ |
| Flusso netto TOA | +43,085 W/m² |
| Flusso netto verso la superficie | +51,928 W/m² |
| Apporto netto alla colonna atmosferica, TOA meno superficie | −8,843 W/m² |
| Precipitazione meno evaporazione mensile | da −1,589 a −0,301 mm |

Il proxy di massa usa le medie mensili di pressione. Le chiusure complete di massa, energia e acqua restano UNBOUNDED perché il coupon pubblicato non lega gli inventari agli estremi e tutti i termini interni. I flussi restano misure di un transiente.

## NEMO Ocean 4.2.0 e scambio con GSW

Verificato il commit `5cf0c3d61b751a102fe9de9c8ffe61a7216946cc` e la licenza CeCILL. Lo stock C1D_PAPA usa una colonna, EOS80, 75 livelli secondo il riferimento e `key_xios key_linssh`. `makenemo -j 0` ha predisposto la configurazione senza compilazione. L'host non dispone di una coppia MPI/netCDF-Fortran configurata per questa build. Il runtime privato non ha `xios.mod` e `libxios` verificati. Le richieste ai due endpoint dell'upstream XIOS sono scadute. Il gate resta bloccato sulla build XIOS2 compatibile con le ABI MPI e NetCDF4/HDF5.

L'archivio ufficiale PAPA v4.0 da 1.976.320 byte è stato recuperato e verificato con MD5 di catalogo e SHA256. Contiene inizializzazione T/S, forcing 2010–2011 e clorofilla, con nomi compatibili con il namelist 4.2.0. Il riferimento upstream menziona anche un archivio v4.2 con cadenza e nomi di forcing diversi. I tentativi JASMIN rispondono 404. La compatibilità temporale e semantica completa del candidato v4.0 è ancora da verificare al runtime. [Configurazioni 4.2.0](https://forge.nemo-ocean.eu/nemo/nemo/-/tree/4.2.0/cfgs) · [Archivio Zenodo](https://zenodo.org/records/3767939) · [Installazione 4.2](https://user-guide-4-2-sites-ca96891ae836fc8a9ff058c84b8c89e58dd45239bb.nemo-ocean.io/install.html)

`exchange_contract.json` specifica SP, SA, temperatura potenziale, in situ e conservativa, riferimento di pressione, supporto verticale, datum e inventari agli estremi. Conserva le 18 conversioni già verificate con GSW 3.6.23 e le sei inversioni R16. Non è stato lanciato un run oceanico e Heat/Water/Salt restano da qualificare.

## Dossier T0 e Deep

Il dossier lega SOURCE, PRE, D12 e G43 alla ratifica newtoniana con R = 6.371.000 m, g = 9,82 m/s² e M = 5,972016160795889×10²⁴ kg. Conserva rotazione siderea 86.164,1 s, inclinazione nominale 23,4°, semiasse 1 AU ed eccentricità zero del disegno autoriale. Restano UNKNOWN lo spettro e il flusso stellare a T0, le specie atmosferiche fisiche, gli stati termici e idrologici iniziali, i flussi e le condizioni al contorno. Restano disponibili sei stock oceanici e atmosferici candidati, senza selezione.

Il remap conservativo a T21 e T42 usa aree di sovrapposizione delle celle parent in sin(latitudine) e longitudine. Conserva area, maschere e primi momenti con errore relativo inferiore a 10⁻¹². I risultati quantificano anche l'area delle celle miste. La risoluzione interna a ogni cella SOURCE rimane un limite della sensibilità. Per T0-M gli input 3D possono essere certificati localmente con autorità propria e boundary/operatore corrispondenti. T0-C richiede endpoint ammessi, misure comuni, flussi uguali e opposti con storage esplicito, conservazione termica e meccanica e supporti disgiunti tra mantello risolto e OneBar.

`deep_alternatives.json` conserva P–T–X, comparatori e limiti per SLB2011, MAGEMin/Perple_X, RTpress e l'opzione di nucleo caldo. Il cambio di densità al punto locale R13 è un confronto interno. Errori fisici fuori dal supporto restano UNBOUNDED. La proposta core resta inattiva e Deep mantiene autorità propria.

## Solver, ABI e HistoryStore

Il solo caso seriale R19 fallito è stato corretto con due aggiornamenti dal residuo originale accumulato in precisione estesa e fattorizzazione LU diretta SuperLU in float64. Nessun vettore di riferimento entra nella costruzione. Il residuo passa da 1,0977×10⁻¹⁴ a 8,2562×10⁻¹⁶, Q2 e velocità congiunta scendono entrambe a circa 9,30×10⁻¹⁶ contro 10⁻¹⁰. Il target aspirazionale 5×10⁻¹⁶ resta insoddisfatto. Si applica il verdetto R20 `PASS_BOUNDED_HYBRID_SUPERLU_REFINEMENT`. Il postflight ereditato emette l'etichetta generica FGMRES, rettificata nella ricevuta. I sette casi qualificati e i FAIL storici R19 e S5 restano in vigore. MINRES/BoomerAMG SPD non dimostrato.

Il coupon ASPECT 3.2.0-pre/deal.II 9.6/PETSc ha prodotto una libreria shared con `--no-undefined`, SHA256 `9dd9af020217d0b6e320403a1067b6d1b19c68a134177ae49a0f6a7fe41fd51d`. Tipo del segnale, constraints e simbolo PETSc sono controllati. L'adapter nativo resta proposta con review distinta e comprende mappa Q2/Q1, ownership, rotazioni, gauge, traccia normale e blocchi. Zero esecuzioni ASPECT e nessuna estensione G49-E.

BIOME4 storico resta 0/12. Contratto pedologico a sei strati, R19 Beyer e Fastscapelib sono acquisiti. Non è emersa nuova custodia P7S. Un futuro input climatico ARCANA dovrà qualificarsi sul proprio supporto.

`A_FULL_MANTLE_ADAPTIVE`, P1-B differenziato, P2, P3, D024/D025, canon v0.3.73, SOURCE e G15-R restano ratificati. `CANON_R_G_SCOPE=PASS`, `T0-R-D=CLOSED_1_OF_8`. Zero M01, integrazioni radiali planetarie, spin-up fisico ARCANA, solve fisici globali, restart fisici, assegnazioni canoniche, traiettorie regionali, produzione BIOME4 e avanzamenti WORLD_HISTORY.

[Receipt](../../experiments/r6_t0_r20/receipt.json) · [Ripristino](../../experiments/r6_t0_r20/RESTORE.md) · [Matrice](../strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json)
