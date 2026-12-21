from measure import *
# A posteriori global re-evolution with center-fitted mesh, never interpolate old state
def repeat(c,n,e,count,fine=1):
 tag=f'g{n}_{e:g}_{c:g}_{fine}'
 run(n,e,c,count,fine);process(tag)
 return np.genfromtxt(tag+'.csv',names=True,delimiter=',')
if __name__=='__main__':
 pilot=np.genfromtxt('g256_0.35_8_1.csv',names=True,delimiter=',')
 if pilot['Kaxis'][18]>10*pilot['Kaxis'][0] and pilot['GH'][20]>.01:
  repeat(8,256,.55,23)
