"""R39 guard attribution on the retained R38 regional state."""
from r38_adaptive import *
from r38_adaptive import Dec, localcontext, G, R
from continue_region import reopen, local_error, two_steps
from preflight import read, write, sha
import time

class DiagnosticAdaptive(Adaptive):
    def __init__(self, work):
        super().__init__(work)
        self.observations=[]
        self.phase="initial"
        self.precision=55

    def column_decimal(self,i,angle,change):
        # Evaluate absolute columns once in extended precision and retain
        # only moment differences relative to identical reference geometry.
        # This avoids the float64 subtraction of ~6e14 J/m² moments.
        with localcontext() as ctx:
            ctx.prec=self.precision
            props=self.props
            top=Dec(float(props["radius"][i]))
            h=top-Dec(RADIUS)
            zr=Dec(-200000)
            rho=[];thick=[]
            r=top
            for j in (0,1):
                density=Dec(float(props["density"][i,j]))*(-Dec(float(change[j]))).exp()
                v=Dec(float(props["mass"][i,j]))/density
                bottom=((r**3-3*v/angle).ln()/3).exp()
                thick.append(r-bottom);rho.append(density);r=bottom
            t=self.ts[i]
            pre=self.pre_nodes[self.model.packet["triangles"][str(t)][0]]
            rhoa=Dec(float(pre["rho_asthenosphere_kg_m3"]))
            moho=h-thick[0];base=moho-thick[1]
            g=Dec(str(G))
            assert base>zr and h>=0
            U=g/2*(rho[0]*((h-zr)**2-(moho-zr)**2)+rho[1]*((moho-zr)**2-(base-zr)**2)+rhoa*(base-zr)**2)
            P=g*(rho[0]*thick[0]+rho[1]*thick[1]+rhoa*(base-zr))
            return U,P

    def properties(self,wrapped):
        state=wrapped["state"];an=wrapped["parent"];p=self.props
        deltaT=an["heat_J"]/p["capacity"]
        rho=p["density"]*np.exp(-an["volume_log_change"])
        with localcontext() as ctx:
            ctx.prec=55
            solid=[Dec(x) for x in wrapped["solid_angle"]]
            area=np.array([float(x*Dec(float(r))**2) for x,r in zip(solid,p["radius"],strict=True)])
            thickness=[];radii=[]
            for i,angle in enumerate(solid):
                top=Dec(float(p["radius"][i]));h=[];r=[float(top)]
                for j in (0,1):
                    volume=Dec(float(p["mass"][i,j]))/Dec(float(rho[i,j]))
                    bottom=((top**3-3*volume/angle).ln()/3).exp()
                    h.append(float(top-bottom));top=bottom;r.append(float(bottom))
                thickness.append(h);radii.append(r)
        thickness=np.array(thickness);radii=np.array(radii)
        P=self.baseP.copy();T=self.baseT.copy();pore=self.basepore.copy()
        thermal=np.zeros_like(deltaT)
        flux_terms=[]
        U=[]
        # Column-level hydrostatics and thermal conservation. Interface heat
        # flux is shared by the adjacent layers at the same spherical face.
        for i,t in enumerate(self.ts):
            factors=rho[i]*thickness[i]/(p["density"][i]*p["thickness"][i])
            for j in (0,1):
                mask=self.layer[i]==j+1
                T[i,mask]+=deltaT[i,j]
                if j==0:
                    P[i,mask]*=factors[0];pore[i,mask]*=factors[0]
                else:
                    p0=G*p["density"][i,0]*p["thickness"][i,0]
                    P[i,mask]=p0*factors[0]+(self.baseP[i,mask]-p0)*factors[1]
            flux,production,k=self.pre_thermal[i]
            resist=thickness[i]/(2*np.asarray(k))
            qtop=flux[0][0]+deltaT[i,0]/resist[0]
            qmid=flux[0][1]+(deltaT[i,1]-deltaT[i,0])/sum(resist)
            qbot=flux[1][1]-deltaT[i,1]/resist[1]
            q=np.array([qtop,qmid,qbot])
            A=np.array(radii[i])**2*float(solid[i])
            face_power=q*A
            radio=np.asarray(production)*p["mass"][i]/rho[i]
            thermal[i]=np.diff(face_power)+radio
            flux_terms.append([*face_power,*radio])
            ref=self.pre_nodes[self.model.packet["triangles"][str(t)][0]].copy()
            ref.update(crust_density_kg_m3=rho[i,0],mantle_density_kg_m3=rho[i,1],
                       crust_thickness_m=thickness[i,0],mantle_lithosphere_thickness_m=thickness[i,1])
            with localcontext() as ctx:
                ctx.prec=55
                current_u,current_p=self.column_decimal(i,solid[i],an["volume_log_change"][i])
                reference_u,reference_p=self.column_decimal(i,self.reference_solid[i],[0.,0.])
                U.append((float(current_u-reference_u),float(current_p-reference_p)))
        # Recover nodal column moments by area-weighted incident support.
        # This is the same unique GPE owner, now with evolving columns.
        weights=np.zeros(len(self.model.ids));moments=np.zeros_like(weights)
        pressures=np.zeros_like(weights)
        for i,t in enumerate(self.ts):
            ix=self.dofs[i][::2]//2
            weights[ix]+=area[i]/3
            moments[ix]+=area[i]*U[i][0]/3
            pressures[ix]+=area[i]*U[i][1]/3
        moment=moments/weights
        normal=self.model.pressure+pressures/weights
        gpe=np.zeros(self.model.n);local={};delta_gpe=np.zeros(self.model.n)
        for i,t in enumerate(self.ts):
            dofs=self.dofs[i];B=self.B[i];ix=dofs[::2]//2
            differences=moment[ix]-moment[ix][0]
            gradient=np.array([B[0,::2]@differences,B[1,1::2]@differences])
            increment=np.tile(-self.area[i]*gradient/3,3)
            force=self.base_forces[t]+increment
            delta_gpe[dofs]+=increment
            gpe[dofs]+=force
            local[t]=force
        cap=2*np.maximum(P-pore,0.)*.6/(math.sqrt(1+.6*.6)-.6)
        ratio=np.max(abs((P-self.baseP)/np.maximum(self.baseP,1.)))
        log_drift=(530000+float(self.baseP.max())*20e-6)/(R*float(self.baseT.min())**2)*float(np.max(abs(T-self.baseT)))+20e-6/(R*float(self.baseT.min()))*float(np.max(abs(P-self.baseP)))
        modulus_drift=float(np.max(abs(rho/p["density"]-1)))
        # Retain isotropic reference moduli (ratified linear elastic model);
        # their alternative density-scaled change is explicitly bounded.
        geometry_drift=float(np.max(np.abs(wrapped["state"]["displacement"]))/1e5)
        normal_drift=float(np.ptp(normal)/np.mean(normal))
        forcing_drift=float(np.linalg.norm(gpe-self.basegpe)/np.linalg.norm(self.baserhs))
        temporal_normal=np.abs((normal-self.model.pressure)/np.maximum(abs(self.model.pressure),1.))
        diagnostics={"P_relative_drift":float(ratio),"log_rate_drift":log_drift,"modulus_alternative_drift":modulus_drift,
                     "geometry_linearization_drift":geometry_drift,"normal_support_drift":normal_drift,
                     "forcing_drift":forcing_drift,"parent_temperature_anomaly_max_K":float(np.max(abs(deltaT)))}
        pindex=np.unravel_index(np.argmax(abs((P-self.baseP)/np.maximum(self.baseP,1.))),P.shape)
        tindex=np.unravel_index(np.argmax(abs(T-self.baseT)),T.shape)
        mindex=np.unravel_index(np.argmax(abs(rho/p["density"]-1)),rho.shape)
        gindex=int(np.argmax(abs(wrapped["state"]["displacement"])))//2
        nindex=int(np.argmax(temporal_normal))
        findex=max(local,key=lambda t:np.linalg.norm(local[t]-self.base_forces[t]))
        def sample(index):
            i,j=map(int,index)
            return {"cell":int(self.ts[i]),"layer":int(self.layer[i,j]),"depth_sample":j}
        owners={"P_relative_drift":sample(pindex),"log_rate_drift":{"temperature":sample(tindex),"pressure":sample(np.unravel_index(np.argmax(abs(P-self.baseP)),P.shape))},
                "modulus_alternative_drift":{"cell":int(self.ts[mindex[0]]),"layer":int(mindex[1])+1},
                "geometry_linearization_drift":{"node":int(self.model.ids[gindex])},
                "normal_support_drift":{"node":int(self.model.ids[nindex]),"spatial_min_node":int(self.model.ids[int(np.argmin(normal))]),"spatial_max_node":int(self.model.ids[int(np.argmax(normal))])},
                "forcing_drift":{"cell":int(findex),"layer":"whole_column","largest_local_force_delta_N":float(np.linalg.norm(local[findex]-self.base_forces[findex]))}}
        diagnostics["GPE_direct_increment_relative"]=float(np.linalg.norm(delta_gpe)/np.linalg.norm(self.baserhs))
        diagnostics["GPE_assembly_cancellation_relative"]=float(np.linalg.norm((gpe-self.basegpe)-delta_gpe)/np.linalg.norm(self.baserhs))
        diagnostics["normal_temporal_relative"]=float(temporal_normal.max())
        row={"phase":getattr(self,"phase","initial"),"diagnostics":diagnostics,"owners":owners,
             "threshold":ACCEPT["parameter_drift"],"violations":[k for k in owners if diagnostics[k]>ACCEPT["parameter_drift"]]}
        self.observations.append(row)
        if row["violations"]:
            raise StepRejected("property/forcing: "+", ".join(f"{key}={diagnostics[key]:.17g}" for key in row["violations"]))
        return {"P":P,"T":T,"pore":pore,"cap":cap,"rho":rho,"thickness":thickness,"area":area,
                "thermal":thermal,"flux_terms":flux_terms,"gpe":gpe,"local_gpe":local,"diagnostics":diagnostics}

    def single(self,before,dt,mode):
        # Predictor and corrected midpoint coefficients across the entire
        # parent. The R37 operator itself remains the frozen implementation.
        local_contract={"limits":{"short_horizon_s":self.authorized_horizon,"dt_s":dt}}
        self.phase=f'{mode}:start'
        start=self.properties(before)
        self.set_properties(start)
        try:
            predicted,_=Candidate.step(self,before["state"],dt,mode,local_contract)
        except (AssertionError,ValueError,RuntimeError) as exc:
            raise StepRejected(f"R37 predictor: {exc}") from exc
        parent_pred,_=self.parent_step(before,predicted,dt,start)
        midstate=dict(before["state"])
        midstate["displacement"]=(before["state"]["displacement"]+predicted["displacement"])/2
        midparent={k:(before["parent"][k]+parent_pred[k])/2 for k in PARENT_KEYS}
        self.phase=f'{mode}:predictor_midpoint'
        midpoint=self.properties(self.wrap(midstate,midparent))
        self.set_properties(midpoint)
        try:
            result,report=Candidate.step(self,before["state"],dt,mode,local_contract)
        except (AssertionError,ValueError,RuntimeError) as exc:
            raise StepRejected(f"R37 corrector: {exc}") from exc
        parent,energy=self.parent_step(before,result,dt,midpoint)
        after=self.wrap(result,parent)
        self.phase=f'{mode}:corrector_end'
        end=self.properties(after)
        midstate["displacement"]=(before["state"]["displacement"]+result["displacement"])/2
        midparent={k:(before["parent"][k]+parent[k])/2 for k in PARENT_KEYS}
        self.phase=f'{mode}:corrected_midpoint'
        corrected=self.properties(self.wrap(midstate,midparent))
        # Independent actual midpoint constitutive check against the
        # final thermodynamic state, with no permissive global norm.
        self.set_properties(corrected)
        stress_mid=(before["state"]["stress"]+result["stress"])/2
        creep=(result["creep_strain"]-before["state"]["creep_strain"])/dt
        reference=self.creep(stress_mid,mode)
        norm=np.linalg.norm(reference,axis=-1)
        error=float(np.max(np.divide(np.linalg.norm(creep-reference,axis=-1),norm,out=np.zeros_like(norm),where=norm>0)))
        if error>ACCEPT["constitutive"]:raise StepRejected("independent local midpoint law")
        sig=vm(result["stress"])
        self.set_properties(end)
        upper=self.rates(result["stress"],"upper")
        relaxation=np.divide(sig,3*self.G*upper,out=np.full_like(sig,np.inf),where=(sig>0)&(upper>0))
        tangent=float(relaxation.min()/4)
        inertia=(self.diagnostic["elastic_crossing_time_s"]/tangent)**2
        if inertia>ACCEPT["quasistatic_error"] or np.max(sig/end["cap"])>=1:raise StepRejected("relaxation or strength")
        # Parent spherical measures remain within their reference tangent
        # model domain; original frame-power defect is monitored separately.
        frame=abs(report["reference_frame_work_J"])/max(report["external_basal_dissipation_J"],1.)
        if frame>ACCEPT["quasistatic_error"]:raise StepRejected("frame projection")
        record={"dt_s":dt,"independent_midpoint_constitutive":error,"parent_energy":energy,
                "parent_properties":end["diagnostics"],"tangent_min_s":tangent,"inertia_scale":inertia,
                "rigid_projection_power_fraction":frame,"max_strength_fraction":float(np.max(sig/end["cap"])),
                "R37_mechanical":{k:report[k] for k in ("midpoint_iterations","parent_energy_relative","central_energy_relative","force_relative","torque_relative","mass_error_kg","stress_change_relative")}}
        return after,record

def probe(work, parent):
    contract=read(parent/"extension_contract.json")
    result=read(parent/"continuation_result.json")
    model=DiagnosticAdaptive(parent)
    model.authorized_horizon=contract["updated_limits"]["conservative_proposed_absolute_horizon_s"]
    _,_,payload=reopen(parent,contract,result["last_checkpoint"])
    main=decode(payload["main"])
    assert payload["main"]==read(parent/"last_state.json")
    trials=read(work/"guard_trial_initial.json")["trials"] if (work/"guard_trial_initial.json").exists() else []
    for h in (6.66824868967026,3.33412434483513,1.,.1,.01,.0027472338046432036,.001,.0001):
        for arm in ("nominal","upper","refined"):
            if any(row["dt_s"]==h and row["arm"]==arm for row in trials):continue
            model.observations=[]
            t=time.perf_counter()
            mode="upper" if arm=="upper" else "nominal"
            before=decode(payload["main" if arm=="nominal" else arm])
            try:
                full,_=model.single(before,h,mode)
                half,_=two_steps(model,before,h,mode,2)
                error=local_error(full,half,before)
                status="PASS" if error["geometry"]<=ACCEPT["geometry_halving"] and error["state_increment"]<=ACCEPT["stress_increment_halving"] else "HALVING_FAIL"
            except StepRejected as exc:
                status=str(exc);error=None
            trials.append({"arm":arm,"dt_s":h,"status":status,"local_error":error,"wall_s":time.perf_counter()-t,"evaluations":model.observations})
            write(work/f"guard_trial_{len(trials):02}.json",trials[-1])
    write(work/"guard_trials.json",{"checkpoint":result["last_checkpoint"],"trials":trials})
if __name__=="__main__":
    probe(Path(sys.argv[1]),Path(sys.argv[2]))
