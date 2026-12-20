# Preservazione del progetto e rischio di perdita della traiettoria

Il seal copre il progetto pubblico e prepara due archivi privati. **La sopravvivenza integrale di P0 e P1 fuori FAIR resta incompleta**. La destinazione privata è in attesa dell'autore. Nessun raw originario è stato cancellato. Una perdita futura è un rischio, non un evento già avvenuto.

| Ambito | Salvato e verificato fuori FAIR | Solo locale o escluso | Effetto della perdita |
|---|---|---|---|
| Sorgenti e test | GitHub, inventario della baseline e controlli Actions. Delta dei due commit storici locali conservati senza applicazione | Overlay e script aggiuntivi nel core. Snapshot upstream soggetti a licenza esclusi | Rischio per strumenti e percorsi non versionati |
| Bitácora, R3/R4/R5, AnchorBridge | Cronologia Git, rapporti, codice AnchorBridge al commit 6e39b2aac2d82a3ef71c751c9f133d4354fde9b1 | ZIP canon originale verificato localmente. Documento autoriale AnchorBridge del 21 settembre 2026 non identificato come file autonomo | L'autorità autoriale non è sostituibile con il codice |
| T0 e mesh | SOURCE/PRE, manifest, mapping, guard e 64442 nodi, 128880 triangoli | Starter NPZ di 218587436 B identico nei tre modi, 25 voci, clock zero. Geometria, colonne, prestress e riferimenti R40 nel core | Rigenerazione completa da T0 non provata |
| Runtime | Lock e ricette, test di compatibilità su runner GitHub | Binari di ritorno R42/R44 nel core. Nessuna copia integrale degli ambienti, MPI, immagini o fonti soggette a restrizioni | Necessaria verifica ABI e licenze |
| Storia compatta | Catalogo R46-I, hash e 215 eventi indicizzati, evidenze Git LFS | Schedule originali, eventi HCH compressi 601257 B, controller, oracle e manifest nel core | Gli hash non ricostruiscono i campi |
| Ultimo R44 | ID, oracoli e codice del lettore | Estratto opzionale locale, 319 oggetti, tre manifest, 78 campi e tre envelope verificati dopo estrazione. SQLite derivato. Nessun restart fisico | Rilettura esterna e nuova evoluzione non dimostrate |
| Pivot e storia raw | Estratti e ricevute | Nove pivot R46-H da 3285499904 B e archivi FAIR integrali non trasferiti | Mancano gli stati intermedi e la capacità di ripetere tutte le query originali |
| Viewer | Sorgenti in Git e demo T0 con 30 array | Versioni R43V e R44_READY nel core, 7 e 16 test backend sintetici locali. 18 frame HTTP su 105 ancore sono evidenza storica | Nessuna garanzia di storico interattivo, grafica delle altre 44 ancore UNKNOWN |
| Verifiche | 21 test sintetici di writer, formato, HCH e indice su GitHub | 156 regressioni ulteriori storicamente PASS, non rieseguite sul runner in questa fase | Qualifica completa sulla nuova macchina da rifare |

## Copertura e limiti dell'audit

Verificati 13 checkout in due registri, un mirror senza alternates e i branch storici. Due commit locali unici su tre riferimenti sono conservati nel bundle incrementale. 270 file di lavoro con blob assenti dal mirror al censimento sono stati salvati nel core. Sono esclusi cache e output temporanei riconosciuti. Lo screening di 58585 percorsi candidati a sorgente ha distinto snapshot esterni, riferimenti, copie, symlink e file assenti. Il core conserva l'inventario delle eccezioni e la selezione locale. Il controllo non dimostra l'assenza di ulteriori dipendenze implicite, risorse esterne, checkout non registrati o credenziali di accesso necessarie in futuro. Non pubblicare il contenuto privato senza revisione.

Il [manifest](PORTABLE_SEAL_MANIFEST.json) separa container originali e derivati. Le nove consegne FAIR R40–R46-I non esportate integralmente sommano 139107975833 B compressi. È una somma di archivi con sovrapposizioni, non una misura dei byte unici persi. Il volume totale delle lacune resta sconosciuto. Le copie di prova sullo stesso host non sono backup indipendenti. Il recupero di una versione pubblica non implica il recupero dei dati privati.

R46-H dimostrò due catene continue sullo schedule registrato. Gli otto rifiuti non furono ripetuti. Il replay dell'intera linea da T0 su hardware diverso resta indimostrato. Gli esiti negativi e i limiti dei provider mantengono autorità.
