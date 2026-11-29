"""Small reference FE Stokes/multiplier operator; not an ASPECT plugin or MPI run."""
import itertools,time
import numpy as np
from scipy.linalg import block_diag,solve_triangular
from numpy.polynomial.legendre import leggauss
from g48_geometry import *
def quadrature(q,dim=3):
 x,w=leggauss(q);indices=list(itertools.product(range(q),repeat=dim));return np.array([[x[i] for i in index] for index in indices]),np.array([np.prod([w[i] for i in index]) for index in indices])
def assemble(cells,q):
 C,maps,points,relations=constraints(cells,2);Cp,pmaps,_,prelations=constraints(cells,1);nv=3*C.shape[1]+3;npres=Cp.shape[1];faces=[]
 for ci,c in enumerate(cells):
  for side in [0,1]:
   if abs(c.bounds[2,side]-side)<1e-12:faces.append((ci,side))
 nl=4*len(faces);A=np.zeros((nv,nv));M=A.copy();B=np.zeros((npres,nv));D=np.zeros((nl,nv));Mp=np.zeros((npres,npres));Ml=np.zeros((nl,nl));F=np.zeros(nv);pint=np.zeros(npres);minJ=1e100;torque=np.zeros(3);force=np.zeros(3);Hlist=[];Tlist=[];Wlist=[];Xlist=[];nlist=[];facetkeys=[]
 z,w=quadrature(q);N,dN=basis(z,2);Q,_=basis(z,1)
 transforms=[]
 for ci,c in enumerate(cells):
  X,J=c.map(z);det=np.linalg.det(J);minJ=min(minJ,float(min(det)));weights=w*det;grad=np.einsum('qni,qij->qnj',dN,np.linalg.inv(J));E=block_diag(np.kron(C[maps[ci]],np.eye(3)),np.eye(3));Ep=Cp[pmaps[ci]];transforms.append(E)
  k=np.zeros((27,3,27,3));dot=np.einsum('qia,qja,q->ij',grad,grad,weights)
  for a in range(3):
   for b in range(3):k[:,a,:,b]=np.einsum('qi,qj,q->ij',grad[:,:,b],grad[:,:,a],weights)+(dot if a==b else 0)
  kl=np.zeros((84,84));kl[:81,:81]=k.reshape(81,81);A+=E.T@kl@E
  V=np.zeros((len(z),84,3))
  for a in range(3):V[:,a:81:3,a]=N
  for a in range(3):V[:,81+a,:]=np.cross(AXES[a],X)
  ml=np.einsum('qia,qja,q->ij',V,V,weights);M+=E.T@ml@E;bl=np.zeros((8,84));bl[:,:81]=-np.einsum('qi,qj,q->ij',Q,grad.reshape(len(z),81),weights);B+=Ep.T@bl@E;Mp+=Ep.T@np.einsum('qi,qj,q->ij',Q,Q,weights)@Ep;pint+=Ep.T@(Q.T@weights)
  r=np.linalg.norm(X,axis=1);phi=np.cos(np.pi*(r-1));pd=-np.pi*np.sin(np.pi*(r-1));pdd=-np.pi**2*phi;f=-(pdd+4*pd/r)[:,None]*np.cross(AXES[2],X);F+=E.T@np.einsum('qia,qa,q->i',V,f,weights);force+=np.einsum('qa,q->a',f,weights);torque+=np.einsum('qa,q->a',np.cross(X,f),weights)
 z2,w2=quadrature(q,2)
 for fi,(ci,side) in enumerate(faces):
  c=cells[ci];zz=np.c_[z2,np.full(len(z2),-1 if side==0 else 1)];X,J=c.map(zz);area=np.cross(J[:,:,0],J[:,:,1]);norm=np.linalg.norm(area,axis=1);n=area/norm[:,None]*(1 if side==1 else -1);weights=w2*norm;N,_=basis(zz,2);V=np.zeros((len(z2),84,3))
  for a in range(3):V[:,a:81:3,a]=N
  for a in range(3):V[:,81+a,:]=np.cross(AXES[a],X)
  H=np.einsum('qia,qa->qi',V,n)@transforms[ci];mu=np.array([((1+sx*z2[:,0])*(1+sy*z2[:,1]))/4 for sx,sy in itertools.product([-1,1],repeat=2)]).T;dl=np.einsum('qi,qj,q->ij',mu,H,weights);D[4*fi:4*fi+4]+=dl;Ml[4*fi:4*fi+4,4*fi:4*fi+4]=np.einsum('qi,qj,q->ij',mu,mu,weights)
  t=np.zeros((len(z2),nl));t[:,4*fi:4*fi+4]=mu;Hlist.append(H);Tlist.append(t);Wlist.append(weights);Xlist.append(X);nlist.append(n);facetkeys.append((ci,side))
 H=np.vstack(Hlist);T=np.vstack(Tlist);wf=np.concatenate(Wlist);XX=np.vstack(Xlist);nn=np.vstack(nlist);K=np.block([[A,B.T,D.T],[B,np.zeros((npres,npres+nl))],[D,np.zeros((nl,npres+nl))]])
 return locals()
def analyze(data):
 d=data;A,M,B,D,K,F=[d[k] for k in ['A','M','B','D','K','F']];nv=d['nv'];npres=d['npres'];nl=d['nl'];Tjoint=np.vstack([B,D]);R=np.zeros((nv,3));R[-3:]=np.eye(3);g=np.r_[np.ones(npres),np.ones(nl)];scale=lambda a:max(np.linalg.norm(a),1e-30)
 metrics={'minimum_jacobian':d['minJ'],'hanging_velocity_nodes':len(d['relations']),'hanging_pressure_nodes':len(d['prelations']),'velocity_dofs':nv,'pressure_dofs':npres,'multiplier_dofs':nl,'Green_relative':np.linalg.norm(Tjoint.T@g)/max(np.linalg.norm(Tjoint),1),'rotation_strain_kernel_relative':np.linalg.norm(A@R)/max(np.linalg.norm(A),1),'rotation_full_kernel_relative':np.linalg.norm(np.vstack([A,B,D])@R)/max(np.linalg.norm(K),1),'forcing_torque_compatibility_relative':np.linalg.norm(R.T@F)/max(np.linalg.norm(F),1),'body_integral_force':d['force'].tolist(),'body_integral_torque':d['torque'].tolist(),'facet_ownership_unique':len(set(d['facetkeys']))==len(d['facetkeys'])}
 W=A+M;L=np.linalg.cholesky(W);dual=block_diag(d['Mp'],d['Ml']);LD=np.linalg.cholesky(dual);Z=solve_triangular(LD,Tjoint,lower=True);Y=solve_triangular(L,Z.T,lower=True).T;sing=np.linalg.svd(Y,compute_uv=False);threshold=1e-10*sing[0];nnull=int(np.sum(sing<threshold));metrics.update(joint_constraint_nullity=nnull,expected_joint_nullity=1,discrete_infsup=float(min(sing[sing>=threshold])) if np.any(sing>=threshold) else 0.,joint_singular_values=sing.tolist())
 eig=np.linalg.eigvalsh(K);nullity=int(np.sum(abs(eig)<1e-10*max(abs(eig))));metrics['full_saddle_nullity']=nullity;metrics['expected_saddle_nullity']=4
 prereq=all(metrics[k]<=1e-10 for k in ['Green_relative','rotation_strain_kernel_relative','rotation_full_kernel_relative','forcing_torque_compatibility_relative']) and nnull==1 and nullity==4 and metrics['discrete_infsup']>=1e-8 and d['minJ']>0
 metrics['mathematical_prerequisites_pass']=prereq
 if not prereq:return metrics,None
 Lrot=M[-3:,:];G=np.zeros((4,len(K)));G[:3,:nv]=Lrot;G[3,nv:nv+npres]=d['pint'];aug=np.block([[K,G.T],[G,np.zeros((4,4))]]);rhs=np.r_[F,np.zeros(npres+nl+4)];solution=np.linalg.solve(aug,rhs);state=solution[:-4];tau=solution[-4:];res=K@state-rhs[:-4];metrics['original_residual_relative']=float(np.linalg.norm(res)/scale(rhs));metrics['gauge_reaction_relative']=float(np.linalg.norm(G.T@tau)/scale(rhs));u=state[:nv];lam=state[nv+npres:];lamq=d['T']@lam;traction=-lamq[:,None]*d['nn'];force=np.einsum('qa,q->a',traction,d['wf']);moment=np.einsum('qa,q->a',np.cross(d['XX'],traction),d['wf']);reaction=-D.T@lam;trans=np.zeros((nv,3));trans[:-3]=np.tile(np.eye(3),(d['C'].shape[1],1));metrics['force_transfer_relative']=float(np.linalg.norm(trans.T@reaction-force)/max(scale(force),scale(reaction),1));metrics['moment_transfer_relative']=float(np.linalg.norm(R.T@reaction-moment)/max(scale(reaction),1));v=np.sin(np.arange(nv)+.234);lhs=float(v@reaction);rhswork=float(-np.dot(lamq*d['wf'],d['H']@v));metrics['virtual_work_relative']=abs(lhs-rhswork)/max(abs(lhs),abs(rhswork),1);metrics['normal_constraint_relative']=float(np.linalg.norm(D@u)/max(scale(u),1));metrics['joint_gauge_velocity_change_bound']='jointconstantnullverified before solve; no output rotation subtraction';metrics['finite_operator_qualified']=all(metrics[k]<=1e-10 for k in ['original_residual_relative','gauge_reaction_relative','force_transfer_relative','moment_transfer_relative','virtual_work_relative','normal_constraint_relative']);metrics['uniform_AMR_stability_theorem']=False;metrics['native_ASPECT_qualified']=False
 return metrics,state
