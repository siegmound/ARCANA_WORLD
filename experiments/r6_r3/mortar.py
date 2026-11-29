"""Trial continuous multiplier restricted from the original quadrature trace."""
from stability import *
old=parent('S0_S1')
path=old/'attempt01/operator_06.npz'
assert sha(path)==json.loads((old/'MANIFEST.json').read_text())['files'][str(path.relative_to(old))]
with np.load(path) as data:
    d={key:data[key] for key in data.files}
cells=mesh(20)
Cp,maps,_,_=constraints(cells,1)
lift=[]
for i,cell in enumerate(cells):
    for side in [0,1]:
        if abs(cell.bounds[2,side]-side)<1e-12:
            lift.extend(Cp[maps[i][side::2]])
lift=np.array(lift)
lift=lift[:,np.any(abs(lift)>1e-13,axis=0)]
A,M,B,Mp,D,T,Ml=[d[k] for k in ['A','M','B','Mp','D','T','Ml']]
Dnew=lift.T@D
Mlnew=lift.T@Ml@lift
Tnew=T@lift
nr=len(A); nq=len(B); nl=len(Dnew)
J=np.vstack([B,Dnew])
K=np.block([[A,J.T],[J,np.zeros((len(J),len(J)))]])
G=np.zeros((4,len(K)))
G[:3,:nr]=M[-3:,:]
G[3,nr:nr+nq]=Mp@np.ones(nq)
rhs=np.r_[d['F'],np.zeros(nq+nl)]
Aug=np.block([[K,G.T],[G,np.zeros((4,4))]])
solution=np.linalg.solve(Aug,np.r_[rhs,np.zeros(4)])
d.update(D=Dnew,Ml=Mlnew,T=Tnew,state=solution[:-4])
result=review(d,cells)
original=np.linalg.norm(K@solution[:-4]-rhs)/max(np.linalg.norm(rhs),1.)
dg=np.linalg.norm(D@solution[:nr])/max(np.linalg.norm(solution[:nr]),1.)
result.update(original_reduced_residual_relative=original,old_DG_normal_residual_relative=dg,
              multiplier_dofs=nl,pass_screen=original<=1e-10 and all(
                  result[k]['nullity']==1 and result[k]['beta']>1e-8 for k in ['L2','Hminus_8','Hminus_16']))
np.savez_compressed(ROOT/'B_mortar20.npz',D=Dnew,Ml=Mlnew,lift=lift,state=d['state'],K=K)
report('B_mortar20.json',result)
