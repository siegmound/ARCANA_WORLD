"""Independent analytic geometry and high-precision Gauss reference for local entries."""
from decimal import Decimal as D, localcontext
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from accuracy import physical
from amr import amr
from manufactured import local

PIN=json.loads((HERE/"contract.json").read_text())["local_assembly"]


def add(x,y):
    return tuple(a+b for a,b in zip(x,y,strict=True))


def scale(s,x):
    return tuple(s*a for a in x)


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def cross(x,y):
    return tuple(x[(i+1)%3]*y[(i+2)%3]-x[(i+2)%3]*y[(i+1)%3] for i in range(3))


E=tuple(tuple(D(i==j) for i in range(3)) for j in range(3))


def gauss(n):
    seeds=np.polynomial.legendre.leggauss(n)[0]
    result=[]
    for seed in seeds:
        t=D(str(seed))
        for _ in range(6):
            l0,l1=D(1),t
            for k in range(2,n+1):
                l0,l1=l1,((2*k-1)*t*l1-(k-1)*l0)/k
            derivative=n*(t*l1-l0)/(t*t-1)
            t-=l1/derivative
        if abs(l1)>D("1e-38"):
            raise ValueError("GAUSS_NEWTON")
        result.append(((t+1)/2,1/((1-t*t)*derivative**2)))
    return result


def mapping(p,lo,width,z):
    a=E[(p//2+1)%3]
    n=scale((-1)**(p%2),E[p//2])
    b=cross(n,a)
    xi,eta,r=(x+w*t for x,w,t in zip(lo,width,z,strict=True))
    r+=1
    d=(1+xi*xi+eta*eta).sqrt()
    rad=scale(1/d,add(n,add(scale(xi,a),scale(eta,b))))
    # Independent derivative from d(e)/dq=(I-ee^T) a/d.
    du=scale(r*width[0]/d,add(a,scale(-dot(a,rad),rad)))
    dv=scale(r*width[1]/d,add(b,scale(-dot(b,rad),rad)))
    dr=scale(width[2],rad)
    return scale(r,rad),(du,dv,dr),rad


def l2(z,i):
    value,partials=[],[]
    for k,t in enumerate(z):
        j=(i//3**(2-k))%3
        value.append(((2*t-1)*(t-1),4*t*(1-t),(2*t-1)*t)[j])
        partials.append((4*t-3,4-8*t,4*t-1)[j])
    return value[0]*value[1]*value[2],tuple(partials[k]*value[(k+1)%3]*value[(k+2)%3] for k in range(3))


def q1(z,j):
    a,b,c=(t if (j>>(2-k))&1 else 1-t for k,t in enumerate(z))
    return a*b*c


def precision(cell):
    p=cell.patch
    lo=[D(str(x)) for x in cell.bounds[:,0]]
    width=[D(str(b))-a for a,b in zip(lo,cell.bounds[:,1],strict=True)]
    with localcontext() as ctx:
        ctx.prec=PIN["reference_decimal_precision"]
        weights=gauss(PIN["quadrature_degree"])
        matrix={(0,0):D(0),(41,48):D(0),(84,0):D(0),(87,41):D(0),
                (100,41):D(0),(100,81):D(0),(103,84):D(0)}
        for points in product(weights,repeat=3):
            z=(points[0][0],points[1][0],points[2][0])
            wt=points[0][1]*points[1][1]*points[2][1]
            X,J,_=mapping(p,lo,width,z)
            cof=[cross(J[(k+1)%3],J[(k+2)%3]) for k in range(3)]
            det=dot(J[0],cof[0])
            def grad(d):
                return tuple(dot(d,[a[k] for a in cof])/det for k in range(3))
            n1,d1=l2(z,13)
            _,d0=l2(z,0)
            _,d2=l2(z,16)
            a,b,c=grad(d0),grad(d1),grad(d2)
            W=wt*det
            matrix[0,0]+=W*(dot(a,a)+a[0]*a[0])
            matrix[41,48]+=W*b[0]*c[2]
            matrix[84,0]-=W*q1(z,0)*a[0]
            matrix[87,41]-=W*q1(z,3)*b[2]
            rot=cross(E[0],X)
            matrix[100,41]+=W*n1*rot[2]
            matrix[100,81]+=W*dot(rot,rot)
            matrix[103,84]+=W*q1(z,0)
        rot_leak=D(0)
        for side in (0,1):
            if cell.bounds[2,side]!=side: continue
            for i,j in product(weights,repeat=2):
                z=(i[0],j[0],D(side))
                X,J,normal=mapping(p,lo,width,z)
                cr=cross(J[0],J[1])
                w=i[1]*j[1]*dot(cr,cr).sqrt()
                l=q1(z,side)
                n1,_=l2(z,13)
                k=(92+4*side,41)
                matrix[k]=matrix.get(k,D(0))+w*l*n1*normal[2]*(2*side-1)
                rot_leak+=w*l*dot(cross(E[0],X),normal)
        return matrix,str(rot_leak)


def s5(c):
    a,m,b,_,f,p,_=local((c,16,None))
    K=np.zeros((104,104))
    K[:84,:84]=a
    K[84:92,:84]=b
    K[100:103,:84]=m[-3:]
    K[103,84:92]=p
    for side in (0,1):
        if c.bounds[2,side]==side:
            face=local((c,16,side))[0]
            K[92+4*side:96+4*side,:84]=face
    K=np.tril(K)+np.tril(K,-1).T
    return K,np.r_[f,np.zeros(20)]


def run(out,export):
    report=[]
    cells=amr(4)
    with export.open() as f:
        for id in PIN["cell_ordinals"]:
            header=next(f).split()
            c=cells[id]
            if list(map(float,header))!=[id,c.patch,*c.bounds.ravel()]:
                raise ValueError("CANONICAL_CELL_ORDER")
            native=np.array([list(map(float,next(f).split())) for _ in range(104)])
            jac=[list(map(float,next(f).split())) for _ in range(3)]
            python,rhs=s5(c)
            operator=native[:,:104]
            blocks={}
            for name,sl,sc in (("primal",slice(0,81),slice(0,81)),
                ("divergence",slice(84,92),slice(0,84)),("normal",slice(92,100),slice(0,84)),
                ("rotation_gauge",slice(100,103),slice(0,84)),("pressure_gauge",slice(103,104),slice(84,92))):
                aa,bb=operator[sl,sc],python[sl,sc]
                blocks[name]=dict(absolute_frobenius=float(np.linalg.norm(aa-bb)),
                    max_abs=float(np.max(abs(aa-bb))),relative=float(np.linalg.norm(aa-bb)/max(np.linalg.norm(bb),1e-30)))
            z=np.asarray([x[:3] for x in jac])
            _,jj=c.map(2*z-1)
            jj*=2
            high,leak=precision(c)
            rows=[dict(indices=k,Decimal=str(v),G49=float(operator[k]),S5=float(python[k]),
                       G49_error=float(abs(D.from_float(float(operator[k]))-v)),S5_error=float(abs(D.from_float(float(python[k]))-v)))
                  for k,v in high.items()]
            report.append(dict(cell=id,blocks=blocks,volume_RHS_max=float(max(abs(rhs-native[:,-1]))),
               jacobian_after_change_of_reference_max=float(np.max(abs(jj-np.array([x[4:] for x in jac]).reshape(-1,3,3)))),
               jacobian_determinant_max=float(max(abs(np.linalg.det(jj)-np.array([x[3] for x in jac])))),
               selected_entries=rows,analytic_rotation_normal_flux_decimal=leak,
               S5_rotation_face_absolute=float(np.linalg.norm(python[92:100,81:84]))))
        if f.read():
            raise ValueError("UNBUDGETED_CELLS")
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
