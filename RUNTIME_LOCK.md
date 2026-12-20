# Ambiente di riferimento ARCANA R46-I

[Lock acquisito](experiments/portable_seal/runtime.json) con versioni, build, piattaforma, licenze disponibili e digest dei 278 record conda e versioni dei 29 pacchetti Python rilevati. I due insiemi si sovrappongono. Si tratta di identità da controllare alla reinstallazione. La presenza futura degli archivi dei canali non è garantita.

Linux Ubuntu 24.04.3, x86_64 little-endian, glibc 2.39, Python 3.12.14, NumPy 2.5.3, g++ 13.3.0. FP80 x87 in slot di 16 byte con 10 significativi, mantissa 63. Il raw preserva anche i byte originali di padding. Il confronto numerico qualificato ignora i sei byte di padding. libzstd.so.1 per la lettura. Bloccare BLAS a un thread come nell'ABI R46-H. Il replay storico ha usato otto thread per i kernel installati, non riavviare il replay.

## Ricostruzione da controllare in futuro

1. Ricreare un ambiente utente isolato in base a [environment-r6-linux.yml](environment-r6-linux.yml). Confrontare ogni package, build e digest con il lock prima di attribuire equivalenza. Per gli asset Viewer confrontare anche package-lock.json e licenze originali. Nel core privato sono presenti i dist con fixture.
2. Verificare gli originali [R42](experiments/r6_t0_r42/RESTORE.md) e [R44](experiments/r6_t0_r44/RESTORE.md). Ricette g++ con -O3 -fopenmp -fno-fast-math -ffp-contract=off -shared -fPIC per return_kernel.cpp e return_extended.cpp. Le due librerie storiche sono nel core privato con readelf. Verificare loader, ABI, libgomp, libstdc++, dipendenze BLAS e identità binarie contro history/R46H/abi_manifest.json prima di qualsiasi utilizzo. Nessun binario nativo è stato avviato per il seal.
3. Per la parte upstream usare [qualifiche R25](experiments/r6_t0_r25/provider_qualification.md), [driver MOM6](experiments/r6_t0_r31/mom6_driver.py) e [ricevuta R34](experiments/r6_t0_r34/receipt.json). Riferimenti ASPECT 3.2.0-pre, ExoPlaSim 3.4.2, MOM6 0400ee402bd428c4b91a802801c1ee6973c059ff e FMS 2bccfd999178ad51e9e353bb10ab035e2486da68. Reperire e verificare separatamente toolchain MPI, PETSc, deal.II, Fortran, NetCDF, NEMO/XIOS, dati termodinamici e licenze. I lock locali non garantiscono la reinstallazione di container o dipendenze private.
4. Per le prove GitHub Actions consultare [workflow](.github/workflows/portable-survival.yml). Ambiente di compatibilità con NumPy 2.2.6 e pytest 8.4.2 su ubuntu-24.04. La sola verifica di fixture non certifica l'ABI di produzione.

Il [censimento Git](experiments/portable_seal/baseline_inventory.json) segnala percorsi assoluti potenziali rilevati con una ricerca testuale. È una selezione euristica. Gli alias e i path relativi tra checkout e consegne richiedono comunque riconciliazione. Evitare sostituzioni globali nelle autorità originali.
