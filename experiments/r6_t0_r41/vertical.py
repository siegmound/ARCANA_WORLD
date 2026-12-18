"""Finite-volume asthenospheric compensation and constrained SOURCE GPE.

Crust and coherent mantle stocks remain material owners. Water has a
common free surface; asthenospheric material moves between adjacent
SOURCE dual cells according to a dissipative thin-channel pressure flux.
"""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from geopotential import Columns
from global_initialization import G,RADIUS
from spherical_inventory import volume,energy

class FiniteColumns(Columns):
    def __init__(self,parent):
        super().__init__(parent)
        faces=self.faces
        pairs=np.sort(np.concatenate((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]])),axis=1)
        self.edges,inv=np.unique(pairs,axis=0,return_inverse=True)
        a,b=self.radial[self.edges[:,0]],self.radial[self.edges[:,1]]
        length=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.sum(a*b,axis=1))*RADIUS
        midpoint=a+b;midpoint/=np.linalg.norm(midpoint,axis=1)[:,None]
        centre=self.radial[faces].mean(axis=1);centre/=np.linalg.norm(centre,axis=1)[:,None]
        c=np.tile(centre,(3,1))
        m=midpoint[inv]
        distance=np.arctan2(np.linalg.norm(np.cross(c,m),axis=1),np.sum(c*m,axis=1))*RADIUS
        dual=np.bincount(inv,weights=np.asarray(distance,float),minlength=len(self.edges))
        self.edge_factor=dual/np.asarray(length,float)
        assert np.min(self.edge_factor)>0
        self.row=np.concatenate((self.edges[:,0],self.edges[:,1],self.edges[:,0],self.edges[:,1]))
        self.col=np.concatenate((self.edges[:,0],self.edges[:,1],self.edges[:,1],self.edges[:,0]))

    def shape_matrix(self,u):
        omega,face,(r,jac,grad)=self.geometry(u)
        local=np.asarray(np.einsum("tij,tijk->tik",grad,jac[self.faces])/3,float)
        dof=(2*self.faces[:,:,None]+np.arange(2)).reshape(-1,6)
        rows=np.repeat(self.faces,6,axis=1).ravel()
        cols=np.tile(dof,(1,3)).ravel()
        vals=np.tile(local.reshape(-1,6),(1,3)).ravel()
        return sparse.coo_matrix((vals,(rows,cols)),shape=(self.n,2*self.n)).tocsr()

    def shape_stiffness(self,geo,shape):
        z,a,b,sea=(geo[k] for k in ("z","a","b","sea"))
        omega=geo["omega"]
        dz=-(z**3-self.ref**3)/(3*omega*z*z)
        da=-(a**3-self.ref**3)/(3*omega*a*a)
        db=-(b**3-self.ref**3)/(3*omega*b*b)
        dpc=-G*self.rw*(sea>z)*dz
        dc=G*dz+dpc/self.rc
        dm=G*da+(dpc+G*self.rc*(dz-da))/self.rm
        dpa=(dpc+G*(self.rc*(dz-da)+self.rm*da))/self.ra
        slope=-(self.rc*volume(a,z)*dc+self.rm*volume(b,a)*dm+self.ra*volume(self.ref,b)*dpa)
        assert np.min(slope)>0
        return (shape.T@sparse.diags(np.asarray(slope,float))@shape).tocsr()

    def stock(self,geo):
        return geo["omega"]*volume(self.ref,geo["b"])

    def fixed(self,u,stock,guess):
        omega,face,(r,jac,grad)=self.geometry(u)
        vc=self.cstock/omega;vm=self.mstock/omega;va=stock/omega
        b=np.cbrt(self.ref**3+3*va);a=np.cbrt(b**3+3*vm);z=np.cbrt(a**3+3*vc)
        sea=np.longdouble(guess["sea"])
        for _ in range(12):
            water=sea>z
            residual=np.sum(omega*volume(z,np.maximum(z,sea)))-self.water0
            ds=residual/np.sum(omega[water]*sea**2)
            sea-=ds
            if abs(residual/self.water0)<2e-15:break
        else:raise ValueError("free sea-level solve")
        wet=np.maximum(sea,z)
        p=G*(self.rc*(z-a)+self.rm*(a-self.ref)+self.rw*np.maximum(sea-z,0))
        masses=np.array([np.sum(omega*self.rc*volume(a,z)),np.sum(omega*self.rm*volume(b,a)),
               np.sum(omega*self.rw*volume(z,wet)),np.sum(omega*self.ra*volume(self.ref,b))])
        assert np.max(abs(masses/self.mass0-1))<1e-12
        components=(energy(a,z,self.rc,self.ref),energy(b,a,self.rm,self.ref),energy(self.ref,b,self.ra,self.ref),energy(z,wet,self.rw,self.ref))
        pc=G*self.rw*np.maximum(sea-z,0);pa=pc+G*self.rc*(z-a)
        lc=G*(z-self.ref)+pc/self.rc
        lm=G*(a-self.ref)+pa/self.rm
        la=p/self.ra;lw=G*(sea-self.ref)
        values=(self.rc*volume(a,z),self.rm*volume(b,a),self.ra*volume(self.ref,b),self.rw*volume(z,wet))
        w=sum(components)-lc*values[0]-lm*values[1]-la*values[2]-lw*values[3]
        w-=np.mean(w)
        wf=np.mean(w[self.faces],axis=1)
        local=-wf[:,None,None]*np.einsum("tij,tijk->tik",grad,jac[self.faces])
        force=np.zeros((self.n,2),dtype=np.longdouble)
        np.add.at(force,self.faces.ravel(),local.reshape(-1,2))
        return dict(z=z,a=a,b=b,sea=sea,pressure=np.mean(p),omega=omega,mass=masses,pressure_error=0.,
            energy=np.sum(omega*sum(components)),force=np.asarray(force,dtype=float),face=face,radial=r,
            column_potential=sum(components),chemical=(lc,lm,la,lw),basal_pressure=p)

    def geometry_with_stock(self,u,guess):
        return self.fixed(u,self.stock(guess),guess)

    def true_delta(self,left,right):
        # The inherited stable energy delta removes the work of local
        # material chemical potentials. Restore the ash transfer term,
        # since the ash stock is now exchanged between cells.
        delta=super().energy_difference(left,right)
        mu=left["chemical"][2]-np.mean(left["chemical"][2])
        transfer=np.sum(mu*self.ra*(self.stock(right)-self.stock(left)))
        return float(np.longdouble(delta)+transfer)

    def flow(self,u,before,dt,eta):
        old=self.stock(before)
        start=self.fixed(u,old,before)
        current=old.copy()
        p0=start["basal_pressure"]
        # Positive conductance on barycentric dual edges. The coefficient
        # is the Poiseuille transmissivity of a 2-D thin viscous channel.
        i,j=self.edges.T
        H=np.asarray(start["b"]-self.ref,float)
        K=(2*H[i]*H[j]/(H[i]+H[j]))**3*self.edge_factor/(12*eta)
        L=sparse.coo_matrix((np.concatenate((K,K,-K,-K)),(self.row,self.col)),shape=(self.n,self.n)).tocsr()
        # The derivative at fixed sea surface; global sea-level coupling
        # is restored by iteration. Solve the linearized midpoint flux.
        z,a=start["z"],start["a"]
        dp_da=np.asarray(G*(self.rc/z**2+(self.rm-self.rc)/a**2-self.rw*(start["sea"]>z)/z**2)/start["omega"],float)
        scale=np.sqrt(dp_da)
        from scipy.sparse import diags,eye
        S=diags(scale)
        A=(eye(self.n,format="csr")+dt/2*(S@L@S)).tocsc()
        from scipy.sparse.linalg import splu
        solver=splu(A)
        logs=[]
        for iteration in range(12):
            middle=self.fixed(u,(old+current)/2,start)
            pm=middle["basal_pressure"]
            # Pair differencing avoids catastrophic row-sum cancellation.
            rate=np.zeros(self.n,dtype=np.longdouble)
            q=np.asarray(K,dtype=np.longdouble)*(pm[j]-pm[i])
            np.add.at(rate,i,q);np.add.at(rate,j,-q)
            residual=np.asarray(current-old-dt*rate,float)
            norm=float(np.linalg.norm(residual)/max(np.linalg.norm(np.asarray(dt*rate,float)),1.))
            logs.append(norm)
            if norm<1e-9 or np.linalg.norm(residual)<=128*np.finfo(np.longdouble).eps*np.linalg.norm(old):break
            correction=solver.solve(-scale*residual)/scale
            # Explicit mass constraint: corrections are conservative.
            correction-=correction.sum()*np.asarray(old/old.sum(),float)
            current+=correction.astype(np.longdouble)
        else:raise ValueError("finite compensation midpoint flux")
        end=self.fixed(u,current,middle)
        delta=self.true_delta(start,end)
        diss=float(dt*np.sum(q*(pm[j]-pm[i])))
        # This is an independent integration remainder, not energy assigned
        # to an unexplained sink. Refine the time slab if the remainder is
        # significant relative to the mechanical physical scale.
        error=abs(delta+diss)
        return end,{"vertical_energy_change_J":delta,"vertical_dissipation_J":diss,
                    "vertical_work_absolute_error_J":error,"vertical_residual":logs[-1],
                    "vertical_iterations":len(logs),"vertical_stock_transfer_m3":float(np.sum(abs(current-old))/2),
                    "max_pressure_spread_Pa":float(np.ptp(end["basal_pressure"]))}
