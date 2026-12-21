import sys,subprocess
def call(*args):subprocess.run([sys.executable,*args],check=True)
if __name__=='__main__':
 call('runs.py')
 names=['g192_0.35_8_1','g256_0.55_8_1','g320_0.35_8_1']
 call('core.py',*names,'g192_0.35_7.6_1','g192_0.35_8.4_1')
 call('rays.py',*names)
 call('adaptive.py')
 call('verify.py')
