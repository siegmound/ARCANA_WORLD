from runs import *
def extend(n,ext,cut):
 name=f'n{n}_{ext}_8';source=base/name;out=base/(name+f'_{cut}')
 out.mkdir(exist_ok=True);m=n//2+ext*n//8;size=m*n*176
 with open(source/'states.bin','rb') as f:
  f.seek(17*size);(out/'input.bin').write_bytes(f.read(size))
 h=period/n;steps=int(np.ceil(.05/(.22*h*.8)))
 p=subprocess.run([str(base/'exc'),str(n),str(h),str(steps),'26','.2',str(m),str(cut)],cwd=out)
 print(out,p.returncode,18+(out/'states.bin').stat().st_size//size,flush=True)
if __name__=='__main__':
 subprocess.run(['g++','-std=c++17','-O3','-march=native','exc.cpp','-o','exc'],check=True)
 with ProcessPoolExecutor(5) as pool:list(pool.map(extend,[192,256,256,256,320],[0,0,1,0,0],[.4,.4,.4,.32,.4]))
