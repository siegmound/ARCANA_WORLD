from flow import *
from concurrent.futures import ProcessPoolExecutor
names=['n256_0_8','n256_1_8','n320_0_8','n192_0_8','n192_1_8','n256_0_8_0.32','n256_0_8_0.4','n320_0_8_0.4','n256_1_8_0.4','n192_0_8_0.4']
def work(name):
 process(name)
 if name.count('_')==2:trace(name,3,32,.42)
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:list(pool.map(work,names))
 trace('n320_0_8',5,32,.42)
