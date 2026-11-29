"""Audit downloaded liquid measurements without fitting phase offsets."""
from base import *
import csv
a=ROOT/'source_data'
with (a/'Ni_Fe11.csv').open() as f:
    reader=csv.reader(f)
    header=next(reader)
    rows=[row for row in reader if row and row[0]]
p=header.index('P(GPa)')
model=header.index('P_model')
values=[float(row[p]) for row in rows]
report('A_liquid_dataset_corrected.json',dict(
    source='https://doi.org/10.22002/dxgqf-tw269',sheet='first exported worksheet',
    states=len(rows),T_nominal_K=sorted(set(float(row[0]) for row in rows)),
    P_GPa=[min(values),max(values)],max_P_model_difference_GPa=max(
       abs(float(row[p])-float(row[model])) for row in rows),
    supersedes='A_liquid_dataset.json: diagnostic selected E_without_correction instead of P_model',
    scope='Liquid P,V,T,E and uncertainties. No relative solid-liquid Gibbs reference.'))
