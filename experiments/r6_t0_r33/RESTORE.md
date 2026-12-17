# Ripristino ARCANA R33

La radice è R6_T0_P1R33_20261218_NEW01. Il FAIR completo è in custodia locale.

1. Clonare il branch evidence/r6-t0-p1r33-20261218-new01 con GIT_LFS_SKIP_SMUDGE=1 e confermare la cache oggetti LFS vuota.
2. Inizializzare Git LFS localmente ed eseguire git lfs pull, git lfs fsck e sha256sum -c SHA256SUMS.
3. Estrarre l’archivio in una directory nuova con experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract --archive … --destination … --report … e confrontare il report con MANIFEST_RECEIPT.json.
4. Usare experiments/r6_t0_r33/verify_r33.py sulla radice dell’estratto. Per il FAIR, aggiungere --replay con una directory nuova. Il replay usa i parent sigillati R31, R32, le fonti ShellSet e SOURCE, e il runtime d’analisi vincolato. Ricalcola la traccia ASPECT sulle osservazioni raw R31, i bilanci regionali, lo stato iniziale MOM6 e il coupon costiero.
5. Le identità degli archivi, il replay e le verifiche remote sono nel receipt R33.
