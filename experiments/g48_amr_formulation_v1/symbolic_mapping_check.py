"""Analytic design identities only; no FE/ASPECT qualification inferred."""
import sys,json
from pathlib import Path
root=Path('/home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1B_RADIAL_REFERENCE_20261129_NEW01');sys.path.insert(0,str(root/'runtime/dependencies'))
import sympy as s
x,y,rad=s.symbols('xi eta r',positive=True);F=rad*s.Matrix([x,y,1])/s.sqrt(1+x*x+y*y);normal=F/rad;checks={}
for j in range(3):
 e=s.eye(3)[:,j];rot=e.cross(F);checks['normal_rotation_'+str(j)]=s.simplify(rot.dot(normal))==0
checks['radius_exact']=s.simplify(F.dot(F)-rad**2)==0
# Physical gradient of e_j cross x is the skew cross-product matrix.
X=s.Matrix(s.symbols('X Y Z'))
for j in range(3):
 J=s.eye(3)[:,j].cross(X).jacobian(X);checks['strain_zero_'+str(j)]=(J+J.T)==s.zeros(3);checks['div_zero_'+str(j)]=s.trace(J)==0
out={'analytic_design_identities_pass':all(checks.values()),'checks':checks,'native_geometry_qualification':False,'hanging_node_qualification':False,'inf_sup_qualification':False,'native_calls':0}
target=root.parent/'R6_G48_AMR_DESIGN_20261129_NEW01'/'SYMBOLIC_IDENTITIES.json'
with target.open('x') as f:json.dump(out,f,indent=2)
print(json.dumps(out))
