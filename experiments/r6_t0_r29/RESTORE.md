# Ripristino della custodia R29

La radice di entrambi gli archivi è R6_T0_P1R29_20261212_NEW01. Il receipt registra identità, SHA256 e stato di pubblicazione.

| Custodia | File | SHA256 manifesto | SHA256 archivio |
| --- | ---: | --- | --- |
| FAIR | 945 | 619be51029e81a3a1ade7c7c2dc82f7bf7a331babb21c00a0f19467cf032af7a | c749d3dac28e73210191f691942c29314802fa1117c6dc139132bffd3cdf825b |
| Estratto GitHub | 19 | d85c8b69168948cc687223890c9035d84d7c367a6875041748c4761dc2d2c39a | b433efc67e3c9cdf22befc754ad641c4aa763d421b2f32525805896767b4fa76 |

1. Verificare lo SHA256 dell’archivio e usare lo strumento arcana_g47_archive.py in experiments/r6_thermo_provider_pilot_v1 con estrazione in una directory nuova. Lo strumento verifica l’inventario completo.
2. Dalla radice del repo, con PYTHONPATH impostato a src e alla radice, eseguire experiments/r6_t0_r29/verify.py sulla radice estratta. Usare l’opzione --fair per il replay di query, supporti, lineage e SHA dei riferimenti nativi nuovi.
3. Per recuperare i riferimenti raw dei 17 rami originari, seguire i receipt R28/R27 mantenendo le loro identità e verificare gli SHA originali. FAIR R29 include lo store e i due indici delle storie. Gli archivi parentali restano nelle custodie corrispondenti.

Per l’estratto remoto, clonare il branch evidence/r6-t0-p1r29-20261212-new01 con GIT_LFS_SKIP_SMUDGE=1 e confermare la cache LFS vuota. Inizializzare Git LFS nella configurazione locale del clone con git lfs install --local. Eseguire git lfs pull, git lfs fsck e la verifica SHA256SUMS prima di estrarre e verificare.

Identità pubblicate. [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/101b07f02a75e8a3e56d9c0dc7a456ae3a3ba791) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/0798fd977acf27085cb56ce8a72eef52b20191d1).
