"""Independent Earth controls; integrate tabulated density, never fit ARCANA."""
import json
import numpy as np
from numpy.polynomial.legendre import leggauss
from acquire import ROOT,sha
G=6.67430e-11
out=ROOT/'earth_controls01';out.mkdir(exist_ok=False)
def integrate(rows,name):
 # Stable reversal preserves the two sides of every zero-width discontinuity.
 if rows[0,0]>rows[-1,0]:rows=rows[::-1]
 assert np.all(np.diff(rows[:,0])>=0) and rows[0,0]==0
 mass=0.;I=0.;pieces=[];xs,ws=leggauss(16)
 for a,b in zip(rows[:-1],rows[1:]):
  ra,rhoa=a[:2];rb,rhob=b[:2]
  if rb==ra:continue
  slope=(rhob-rhoa)/(rb-ra);c=rhoa-slope*ra;start=mass
  def m(r):return start+4*np.pi*(c*(r**3-ra**3)/3+slope*(r**4-ra**4)/4)
  pressure=0.
  for x,w in zip(xs,ws):
   r=(ra+rb)/2+x*(rb-ra)/2;pressure+=w*(rb-ra)/2*(c+slope*r)*G*m(r)/r**2
  mass=m(rb);I+=8*np.pi/3*(c*(rb**5-ra**5)/5+slope*(rb**6-ra**6)/6);pieces.append({'a':ra,'b':rb,'m_a':start,'m_b':mass,'dP':pressure})
 radius=rows[-1,0];Pc=sum(p['dP'] for p in pieces)
 result={'model':name,'R_m':radius,'mass_kg':mass,'g_m_s2':G*mass/radius**2,'Pc_Pa_integrated':Pc,'I_MR2':I/(mass*radius**2),'rows':len(rows),'duplicate_interface_rows':int(np.sum(np.diff(rows[:,0])==0)),'method':'piecewise linear density, exact polynomial mass/inertia,16pointGauss hydrostatic pressure; all duplicate interfaces preserved','used_as_ARCANA_fit_target':False}
 np.savetxt(out/(name+'_SI.csv'),rows,delimiter=',',header='r_m,rho_kg_m3,P_source_Pa,g_source_m_s2',comments='')
 return result
prem=ROOT/'vendor/burnman-2.1/burnman/data/input_seismic/prem.txt';p=np.loadtxt(prem);pr=np.c_[p[:,1],p[:,3],p[:,2],np.full(len(p),np.nan)]
rem=ROOT/'sources/REM1D_layer_properties.txt';numeric=[]
for line in rem.read_text().splitlines():
 items=line.split()
 if items and items[0].isdigit():numeric.append([float(x) for x in items])
r=np.array(numeric);rr=np.c_[r[:,1]*1000,r[:,3]*1000,r[:,-4]*1e9,r[:,-1]]
results=[integrate(pr,'PREM_QL6_no_ocean'),integrate(rr,'REM1D')];results[0]['density_header_conflict']='header says g/m^3 but numeric2600 and upstream PREM reader uses SI directly; no multiplication; input scope is no-ocean variant'
results[1]['source_center_pressure_Pa']=rr[0,2];results[1]['source_surface_g_m_s2']=rr[-1,3]
metadata=json.loads((ROOT/'sources/REM1D_zenodo_metadata.json').read_text());matches=[]
import hashlib
for f in metadata['files']:
 if f['key'] in ['REM1D_layer_properties.txt','REM1D.cards','REM1D_evaluate.py']:
  candidate=ROOT/'sources'/f['key'];matches.append({'file':f['key'],'metadata_checksum':f['checksum'],'verified':candidate.exists() and 'md5:'+hashlib.md5(candidate.read_bytes()).hexdigest()==f['checksum']})
(ROOT/'earth_controls01/RESULT.json').write_text(json.dumps({'controls':results,'REM1D_license':metadata['metadata']['license'],'REM1D_metadata_checksum_checks':matches,'source_sha256':{prem.name:sha(prem),rem.name:sha(rem)},'thermodynamic_EOS_fields':None,'benchmark_only':True},indent=2));print(json.dumps(results))
