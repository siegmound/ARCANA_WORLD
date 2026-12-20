"""Reconcile candidate retention with each original branch's own geometry check."""
from analyze import rows,W
import csv,json
from collections import defaultdict
units={'clock':'s','u':'m','v':'m/s','stress':'Pa','geo/z':'m','geo/a':'m','geo/b':'m','geo/sea':'m',
       'geo/mass':'kg','geo/basal_pressure':'Pa','geo/pressure':'Pa','geo/pressure_error':'placeholder 0',
       'geo/energy':'J','geo/omega':'sr','geo/face':'sr','geo/radial':'unit vector','geo/force':'N',
       'geo/column_potential':'J/sr','restart_envelope':'JSON bytes','ledger':'J','heat':'J','basal':'N',
       'prestrain':'m reference displacement',**{'geo/chemical/'+str(i):'J/kg' for i in range(4)}}
def main():
    geom={(r['checkpoint'],r['mode']):r for r in map(json.loads,(W/'geometry.jsonl').read_text().splitlines())}
    assert len(geom)==132
    data=list(rows('field_inventory'))
    with (W/'qualified_fields.csv').open('x') as out:
        writer=csv.DictWriter(out,fieldnames=list(data[0])+['identity','dependency'])
        writer.writeheader()
        for row in data:
            miss=geom[row['checkpoint'],row['mode']]['numeric_misses']
            if miss and row['field'].startswith('geo/'):row['tier']='retain full geometry'
            row['units']=units[row['field']]
            derived=row['tier'].startswith('derived')
            row['identity']='numerical-bit' if derived else 'raw'
            row['dependency']='phase_reference u b sea mass columns ABI' if derived else 'original marker + checksummed chunks'
            writer.writerow(row)
if __name__=='__main__':main()
