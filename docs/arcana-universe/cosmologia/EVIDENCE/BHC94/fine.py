from runs94 import *
if __name__=='__main__':
 code=(src/'gh.cpp').read_text()
 assert code.count('dt=.05/ns')==1
 (root/'fine.cpp').write_text(code.replace('dt=.05/ns','dt=.025/ns'))
 subprocess.run(['g++','-std=c++17','-O3','-march=native','fine.cpp','-o','fine'],check=True)
 n=192;e=.60;h=period/n;m=n//2
 path=root/'g192_2';path.mkdir(exist_ok=True)
 initial(n,e,8).tofile(path/'input.bin')
 p=subprocess.run([str(root/'fine'),str(n),str(h),str(int(np.ceil(.025/(.16*h*(1-e))))),'52',str(e),str(m)],cwd=path)
 assert p.returncode==0
