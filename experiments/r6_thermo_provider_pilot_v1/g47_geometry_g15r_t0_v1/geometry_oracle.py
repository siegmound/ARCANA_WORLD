"""Topology-selected paired geometry evaluator; never nearest-neighbour fits."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parents[1]));import arcana_g47_program as p
ROOT=p.ROOTS['A'];CASE=ROOT/'native_L1_AMR1_p1_geometry_NEW01'

def keyed(path,columns):
 ks=[];values=[]
 for line in path.read_text().splitlines():
  a=line.split();ks.append(a[0]);values.append([float(x) for x in a[1:]])
 x=np.array(values);p.need(x.ndim==2 and x.shape[1]==columns and np.isfinite(x).all(),'GEOMETRY_SCHEMA');return ks,x

def evaluate(case,order):
 keys,a=keyed(case/'output'/f'G47_PAIRED_FACES_Q{order}.dat',26);tk,t=keyed(case/'output'/f'G47_PAIR_TOPOLOGY_Q{order}.dat',18)
 p.need(len(tk)==len(set(tk)),'DUPLICATE_FACE');top={k:row for k,row in zip(tk,t)};counts={}
 for k,row in zip(keys,a):counts.setdefault(k,[]).append(int(row[0]))
 p.need(set(counts)==set(tk),'MISSING_FACE');p.need(all(sorted(v)==list(range(order**2)) for v in counts.values()),'QUADRATURE_FACE_COVERAGE')
 for k,row in top.items():
  cv=row[6:10].astype(int);fv=row[10:14].astype(int);perm=row[14:18].astype(int)
  p.need(sorted(perm)==[0,1,2,3] and np.array_equal(cv,fv[perm]),'WRONG_SUBFACE_PERMUTATION')
 # FEFaceValues uses global face reference coordinates, whereas exported vertex
 # incidence uses cell-local order. Undo only that known D4 reference relabelling.
 # No physical coordinates, field values or distance minimization select a pairing.
 raw=a.copy()
 for key in counts:
  ids=np.array([i for i,k in enumerate(keys) if k==key]);group=raw[ids]
  for i in ids:
   matches=np.flatnonzero(np.max(abs(group[:,6:8]-raw[i,4:6]),axis=1)<1e-14)
   p.need(len(matches)==1,'REFERENCE_QUADRATURE_BIJECTION')
   j=ids[matches[0]]
   for lo,hi in [(3,4),(6,8),(11,14),(17,20),(23,26)]:a[i,lo:hi]=raw[j,lo:hi]
 p.need(np.all(a[:,2:4]>0),'NONPOSITIVE_FACE_JACOBIAN');n0=a[:,14:17];n1=a[:,17:20];p.need(np.max(abs(np.linalg.norm(n0,axis=1)-1))<1e-12 and np.max(abs(np.linalg.norm(n1,axis=1)-1))<1e-12,'NORMAL_LENGTH')
 gap=np.linalg.norm(a[:,8:11]-a[:,11:14],axis=1);oriented=np.linalg.norm(a[:,2,None]*n0+a[:,3,None]*n1,axis=1)/(a[:,2]+a[:,3]);du=np.linalg.norm(a[:,20:23]-a[:,23:26],axis=1)/np.maximum(np.linalg.norm(a[:,20:23],axis=1),1.)
 coarse=a[:,1]==1;regular=~coarse
 p.need(regular.any() and coarse.any(),'ACTUAL_HANGING_FACE_REQUIRED');p.need(np.max(gap[regular])<=1e-10,'CONFORMING_GEOMETRY_CHANGED');p.need(np.max(oriented[regular])<=1e-10,'REVERSED_OR_WRONG_NORMAL');p.need(np.max(du[regular])<=1e-12,'CONFORMING_TRACE_H_VIOLATION')
 return {'order':order,'pairs':len(tk),'adaptive_pairs':sum(int(r[0]) for r in t),'points':len(a),'conforming_gap_max':float(max(gap[regular])),'adaptive_gap_max':float(max(gap[coarse])),'conforming_oriented_measure_relative_max':float(max(oriented[regular])),'adaptive_oriented_measure_relative_max':float(max(oriented[coarse])),'reference_H_solution_trace_jump_max':float(max(du)),'native_geometry_pair_gate':bool(max(gap)<=1e-10 and max(oriented)<=1e-10),'no_quad_permutation_fit':True,'reference_pairing':'unique equality of native global face UV; retained raw local-vertex permutation independently validated'}

def main():
 p.check('A');rows=[evaluate(CASE,n) for n in [3,5,7]];_,b=keyed(CASE/'output/G47_NESTED_ROOT_BOUNDARY.dat',10);x=b[:,4:7];normal=b[:,7:10];w=b[:,3];radial=np.linalg.norm(x,axis=1);cross=np.cross(x,normal);tangency=np.linalg.norm(cross,axis=1)/np.maximum(radial,1e-300)
 candidate={'variant':'NESTED_SUBPARAMETRIC instantiated root Q1 strict restrictions','hierarchy_conformity':'by construction each child is parent restriction; physical root boundary remains polynomial, not a sphere','three_rigid_motion_tangency_max':float(max(tangency)),'rotation_normal_L2_by_axis':np.sqrt(np.sum(w[:,None]*cross**2,axis=0)).tolist(),'shape_error_reference_sphere_max':float(max(np.minimum(abs(radial-.5),abs(radial-1.)))),'exact_rigid_reproduction':'coordinate functions belong to Q1 subset Q2 on this candidate, but mechanical tangent space gate fails','boundary_gate_pass':bool(max(tangency)<=1e-10),'native_candidate_solve_attempted':False,'status':'BLOCKED_POLYNOMIAL_BOUNDARY_NOT_TANGENT_TO_ALL_THREE_ROTATIONS'}
 report={'status':'G47_GEOMETRY_DIAGNOSED_NESTED_CANDIDATE_BOUNDARY_BLOCKED','native_paired_geometry':rows,'candidate':candidate,'second_candidate':'DESIGN_ONLY_EXACT_CURVED_SPACE_OR_VARIATIONAL_BOUNDARY_REQUIRES_EXPLICIT_NATIVE_FORMULATION; not an admitted old-Q2 provider','operator_and_rank_expansion':'NOT_RUN_AFTER_FAILED_PREREQUISITE','rigid_kernel_gauge':'NOT_ADMITTED','pressure_datum':'G46_FAILURE_RETAINED_NOT_RECOVERED','raw_rank_velocity_parity':'NOT_RUN_NEW_VARIANT','restart':'G46_QUALIFIED_CONFIGURATION_CARRIED; candidate_restart_UNQUALIFIED','single_solution_H_trace_scope':'checks actual native field, not asserted complete physical trace-space proof when geometry gaps exist',**p.SCOPE};p.write(ROOT/'GEOMETRY_REPORT.json',report);print('G47_GEOMETRY',rows,'CANDIDATE',candidate,flush=True)
if __name__=='__main__':main()
