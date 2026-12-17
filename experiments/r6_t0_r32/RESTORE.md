# Ripristino ARCANA R32

La radice è R6_T0_P1R32_20261218_NEW01. Il FAIR completo rimane nella custodia locale.

1. Clonare il branch evidence/r6-t0-p1r32-20261218-new01 con GIT_LFS_SKIP_SMUDGE=1 e confermare che la cache oggetti LFS è vuota.
2. Inizializzare Git LFS localmente, eseguire git lfs pull, git lfs fsck e sha256sum -c SHA256SUMS.
3. Estrarre l’archivio in una directory nuova con experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract --archive … --destination … --report … e confrontare il report con MANIFEST_RECEIPT.json.
4. Usare experiments/r6_t0_r32/verify.py sulla radice dell’estratto. Per il FAIR, usare lo stesso verificatore con --replay e una nuova directory di report. Il replay usa i parent sigillati R31, R30, SOURCE e le evidenze ShellSet regionali. La verifica della costa ricalcola i bilanci dalle matrici conservate.
5. Le identità degli archivi, il replay e la verifica dei dati remoti sono nel receipt della campagna.
