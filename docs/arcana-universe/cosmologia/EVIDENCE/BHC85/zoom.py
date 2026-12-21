from solve import *
# shorten output interval and recompute the CFL subdivision
src=Path('gh.cpp').read_text().replace('dt=.05/ns','dt=.01/ns')
Path('zoom.cpp').write_text(src)
subprocess.run(['g++','-std=c++17','-O3','-march=native','zoom.cpp','-o','zoom'],check=True)
n=192;e=.35;h=period/n
with tempfile.TemporaryDirectory() as temp:
 os.chdir(temp);initial(n,e,8).tofile('input.bin')
 steps=int(np.ceil(.01/(.22*h*(1-e))))
 subprocess.run([str(base/'zoom'),str(n),str(h),str(steps),'76',str(e)],check=True)
 a=np.memmap('states.bin',dtype=float,mode='r',shape=(76,n//2,n,22))
 np.savez_compressed(base/'central.npz',v=np.array(a[:,:3,0,:]),loops=np.array(a[:,0,:,7:9]))
