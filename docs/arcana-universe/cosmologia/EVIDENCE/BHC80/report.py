from audit import *
import matplotlib.pyplot as plt
rows=list(csv.DictReader(open('phase.csv')))
assert len(rows)==114
with open('diagnostics.csv','w') as stream:
 w=csv.writer(stream);w.writerow(['file','tauEndVisible','lossAll','lossX','firstTrapInitial','maxAnti','maxNull','maxMassResidual'])
 for r in list(csv.DictReader(open('index.csv')))+rows:
  d=valid(read(r['file']))
  if not (r['file'].startswith('flow') or r['file'].startswith('p_')):continue
  d=d[d['outer']>.90]
  assert d['firstTrap'][0]>0
  def loss(field):
   a=d['tau'][d[field]<1/np.sqrt(1.25)]
   return a[0] if a.size else ''
  w.writerow([r['file'],d['tau'][-1],loss('core'),loss('coreX'),d['firstTrap'][0],max(d['anti']),max(d['nullResidual']),max(d['massResidual'])])
fig,axs=plt.subplots(1,2,figsize=(11,4.7),layout='constrained')
for D,col in [(5,'#216493'),(6,'#c14926')]:
 for A,ls in [(0,'-'),(.25,'--')]:
  d=valid(read(f'p_{D}_640_1_{4 if A else 0}_{A}_1.24.csv'))
  d=d[d['outer']>.90]
  axs[0].plot(d['tau'],d['core'],ls,color=col,label=str(D)+'D · '+('tre modi eccitati' if A else 'riferimento'))
for j,col,label in [(5,'#964032','Momento iniziale'),(6,'#06756b','Campo spostato')]:
 d=valid(read(f'p_5_960_1_{j}_0.25_1.3.csv'))
 d=d[d['outer']>.9]
 for key,ls in [('core','-'),('coreX',':')]:
  axs[1].plot(d['tau'],d[key],ls,color=col,label=label+(' · tutti' if key=='core' else ' · solo x'))
for a,title in zip(axs,['Pari raggio di riferimento, griglia 640','Pari energia e flusso iniziali, 5D, griglia 960']):
 a.axhline(1/np.sqrt(1.25),ls='--',color='#535961',lw=1,label='Soglia')
 a.set(xlabel='Tempo proprio centrale',ylabel='Raggio connesso / L',title=title,ylim=(-.04,1.05))
 a.grid(alpha=.12);a.legend(frameon=False,fontsize=9,loc='center right');a.spines[['top','right']].set_visible(False)
fig.suptitle('γ = 1   •   ampiezza delle perturbazioni 0,25',fontsize=14)
fig.savefig('confronto.png',dpi=180)
