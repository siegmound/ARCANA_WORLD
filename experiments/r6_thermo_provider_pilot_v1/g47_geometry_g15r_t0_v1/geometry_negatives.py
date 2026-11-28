"""Mutate retained native geometry artifacts through the production evaluator."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]));import arcana_g47_program as p
sys.path.insert(0,str(p.CODE));import geometry_oracle as oracle
ROOT=p.ROOTS['A']

def main():
 p.check('A');out=ROOT/'GEOMETRY_NEGATIVES_NEW01';out.mkdir();source=oracle.CASE/'output';rows=[]
 # Production baseline itself detects an AMR geometry failure, while conforming
 # interfaces provide the independent positive coordinate-frame control.
 baseline=oracle.evaluate(oracle.CASE,3);p.need(not baseline['native_geometry_pair_gate'],'EXPECTED_RETAINED_AMR_COUNTEREXAMPLE')
 for name,expected in [('wrong_subface_permutation','WRONG_SUBFACE_PERMUTATION'),('reversed_normal','REVERSED_OR_WRONG_NORMAL'),('missing_face','MISSING_FACE'),('duplicate_face','DUPLICATE_FACE'),('changed_geometry','CONFORMING_GEOMETRY_CHANGED')]:
  case=out/name;d=case/'output';d.mkdir(parents=True)
  points=(source/'G47_PAIRED_FACES_Q3.dat').read_text().splitlines();top=(source/'G47_PAIR_TOPOLOGY_Q3.dat').read_text().splitlines();idx=next(i for i,l in enumerate(points) if float(l.split()[2])==0);key=points[idx].split()[0]
  if name=='wrong_subface_permutation':
   v=top[0].split();v[-1],v[-2]=v[-2],v[-1];top[0]=' '.join(v)
  elif name=='reversed_normal':
   for j,line in enumerate(points):
    v=line.split()
    if v[0]==key:
     for c in range(15,18):v[c]=str(-float(v[c]))
     points[j]=' '.join(v)
  elif name=='missing_face':points=[l for l in points if l.split()[0]!=key]
  elif name=='duplicate_face':top.append(top[0])
  elif name=='changed_geometry':
   v=points[idx].split();v[9]=str(float(v[9])+1e-4);points[idx]=' '.join(v)
  (d/'G47_PAIRED_FACES_Q3.dat').write_text('\n'.join(points)+'\n');(d/'G47_PAIR_TOPOLOGY_Q3.dat').write_text('\n'.join(top)+'\n')
  actual=None
  try:oracle.evaluate(case,3)
  except RuntimeError as e:actual=str(e)
  p.need(actual==expected,'NEGATIVE_WRONG_REJECTION:'+name+':'+str(actual));rows.append({'mutation':name,'rejection':actual,'screen_pass':True,'production_evaluator':str(Path(oracle.__file__))})
 parent=p.previous.OUT/'NEGATIVE_OPERATOR_DATUM_NEW01/REPORT.json' if hasattr(p.previous,'OUT') else p.EV/'R6_G46_CONSTRAINED_GAUGE_DATUM_NEW01/NEGATIVE_OPERATOR_DATUM_NEW01/REPORT.json'
 # These remain prior-code scope, not fresh MPI/ghost qualification of a new map.
 p.write(out/'REPORT.json',{'screen_pass':True,'new_actual_geometry_negatives':rows,'retained_operator_negatives':{'path':str(parent),'sha256':p.sha(parent),'scope':'unchanged G46 H/C/MPI evaluators only; no new distributed geometry provider qualified'},'baseline':baseline,**p.SCOPE});print('G47_GEOMETRY_NEGATIVES_PASS',len(rows),flush=True)
if __name__=='__main__':main()
