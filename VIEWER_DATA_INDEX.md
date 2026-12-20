> Sospensione attiva. Fuori FAIR è verificata la fixture Git T0. Accesso ai frame storici subordinato alla disponibilità delle dipendenze. [Limiti](LOSS_AND_LIMITATIONS.md).

# Viewer · dati R6

[Ingresso](PROJECT_LEDGER/README.md) · [Ripristino](experiments/r6_t0_r46i/RESTORE.md)

Il provider R43V serve le 105 ancore antecedenti (14 R40, 36 R41, 55 R42). Anche R44_READY ha esposto 105 ancore. Per le 44 ancore aggiuntive R44 usare il catalogo storico, disponibilità grafica UNKNOWN. La chiave comprende history, branch, checkpoint, modalità e campo. Usare nominal, lower_viscosity o upper_viscosity. La mappa dei provider verificata è in [view.py](experiments/r6_t0_r45c/view.py). Nessuna nuova qualifica grafica.

Usare checkpoint ID per la catena, restore-plan ID per i riferimenti e dependencies ID per il pivot. Le radici logiche corrispondono agli artefatti FAIR della fase, R40-continuation per i primi stati. R44 conserva il raw byte-exact. I nove pivot R46-H consentono interrogazioni numeriche solo sullo stesso ABI con schedule registrato. I frame sono derivati. Una cache locale deve essere temporanea e separata per versione, ABI e fidelity. In assenza di manifest o provider verificati riportare UNKNOWN. Nessuna interpolazione vale come checkpoint o prova di rottura.
