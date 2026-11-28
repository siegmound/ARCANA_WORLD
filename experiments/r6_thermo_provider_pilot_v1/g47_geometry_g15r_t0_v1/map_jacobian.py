"""Independent sampled Jacobian of the actual exported tensor Q4 map."""
import sys
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as poly
from numpy.polynomial.legendre import leggauss
sys.path.insert(0,str(Path(__file__).parents[1]));import arcana_g47_program as p
sys.path.insert(0,str(p.CODE));import geometry_oracle as oracle
ROOT=p.ROOTS['A']

def evaluate(path):
 keys,a=oracle.keyed(path,8);cells={}
 for key,row in zip(keys,a):cells.setdefault(key,[]).append(row)
 rows=[]
 for key,values in cells.items():
  x=np.array(values);p.need(len(x)==125 and len(set(x[:,1]))==125,'MAP_CONTROL_COVERAGE');nodes=[np.unique(x[:,k]) for k in range(2,5)];p.need(all(len(z)==5 for z in nodes),'Q4_SUPPORT_GRID');tensor=np.zeros((5,5,5,3));seen=set()
  for r in x:
   index=tuple(int(np.flatnonzero(z==r[2+k])[0]) for k,z in enumerate(nodes));p.need(index not in seen,'DUPLICATE_MAP_SUPPORT');seen.add(index);tensor[index]=r[5:8]
  for order in [3,5,7]:
   g,w=leggauss(order);g=(g+1)/2;w=w/2;q=np.array(np.meshgrid(g,g,g,indexing='ij')).reshape(3,-1).T;weights=np.prod(np.array(np.meshgrid(w,w,w,indexing='ij')).reshape(3,-1),axis=0);b=[];d=[]
   for dim,z in enumerate(nodes):
    coeff=[poly.polyfromroots(np.delete(z,i))/np.prod(z[i]-np.delete(z,i)) for i in range(5)];b.append(np.array([poly.polyval(q[:,dim],c) for c in coeff]).T);d.append(np.array([poly.polyval(q[:,dim],poly.polyder(c)) for c in coeff]).T)
   jac=np.stack([np.einsum('qi,qj,qk,ijkc->qc',*(d[k] if k==dim else b[k] for k in range(3)),tensor,optimize=True) for dim in range(3)],axis=2);det=np.linalg.det(jac);p.need(np.isfinite(det).all() and min(det)>0,'NONPOSITIVE_VOLUME_JACOBIAN');rows.append({'cell':key,'order':order,'minimum_detJ':float(min(det)),'maximum_detJ':float(max(det)),'volume':float(weights@det)})
 return {'cells':len(cells),'minimum_detJ':min(r['minimum_detJ'] for r in rows),'maximum_detJ':max(r['maximum_detJ'] for r in rows),'volume_by_order':{str(o):sum(r['volume'] for r in rows if r['order']==o) for o in [3,5,7]},'cell_results':rows,'screen_pass':True,'scope':'Q4 polynomial mapping reconstructed from actual native support samples; positive sampled determinant only, not a rigorous whole-cell interval bound'}

def main():
 p.check('A');contract=p.CODE/'map_jacobian_contract.json';p.need(p.sha(contract)==p.sha(ROOT/contract.name),'JACOBIAN_CONTRACT_DRIFT');source=oracle.CASE/'output/G47_MAP_CONTROLS.dat';positive=evaluate(source);out=ROOT/'MAP_JACOBIAN_NEW01';out.mkdir();rows=[]
 for line in source.read_text().splitlines():
  v=line.split();v[6]=str(-float(v[6]));rows.append(' '.join(v))
 negative=out/'REFLECTED_MAP_CONTROLS.dat';negative.write_text('\n'.join(rows)+'\n');reason=None
 try:evaluate(negative)
 except RuntimeError as e:reason=str(e)
 p.need(reason=='NONPOSITIVE_VOLUME_JACOBIAN','REFLECTION_NEGATIVE_NOT_REJECTED');p.write(out/'REPORT.json',{'screen_pass':True,'contract_sha256':p.sha(contract),'actual_native_geometry':positive,'negative_rejection':reason,'negative_is_diagnostic_mutation_not_candidate':True,**p.SCOPE});print('Q4_JACOBIAN_SAMPLED_PASS',positive['cells'],positive['minimum_detJ'],flush=True)
if __name__=='__main__':main()
