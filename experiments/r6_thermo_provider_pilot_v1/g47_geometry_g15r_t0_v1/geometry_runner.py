"""Minimal isolated native G47 paired-geometry export; static time0 only."""
import sys,re,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]));import arcana_g47_program as p
ROOT=p.ROOTS['A']

def build():
 work=ROOT/'plugin_build_NEW01';work.mkdir();shutil.copy2(p.CODE/'arcana_g47.cc',work/'arcana_g47.cc');(work/'CMakeLists.txt').write_text('cmake_minimum_required(VERSION 3.13.4)\nfind_package(Aspect 2.4.0 REQUIRED HINTS /home/dealii/aspect)\nDEAL_II_INITIALIZE_CACHED_VARIABLES()\nproject(arcana_g47)\nadd_library(arcana_g47 SHARED arcana_g47.cc)\nASPECT_SETUP_PLUGIN(arcana_g47)\n')
 state,container,root,*_=p.previous.prior.old.runtime();prefix=[str(state/'bin/proot-x86_64-4_8_0'),'-r',str(root),'-b','/proc','-b','/dev','-b',str(work)+':/tmp','-w','/tmp']
 for name,args in [('configure',['/usr/bin/cmake','-S','/tmp','-B','/tmp/build','-DAspect_DIR=/home/dealii/aspect']),('compile',['/usr/bin/cmake','--build','/tmp/build','--target','arcana_g47.release','--parallel','1'])]:
  out=work/name;out.mkdir();r=p.supervise('A',out,prefix+args,{'HOME':'/home/dealii','USER':'dealii','PATH':'/usr/bin:/bin','TMPDIR':'/tmp','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1'},cpu=63);p.need(r['exit_code']==0,'GEOMETRY_BUILD_FAILED:'+name)
 lib=work/'build/libarcana_g47.release.so';p.write(work/'IDENTITY.json',{'source_sha256':p.sha(work/'arcana_g47.cc'),'plugin_sha256':p.sha(lib)});return lib

def case(plugin):
 name='native_L1_AMR1_p1_geometry_NEW01';work=ROOT/name;work.mkdir();(work/'output').mkdir();spec={'name':name,'family':'forced','base_refinement':1,'adaptive_cycles':1,'ranks':1,'gauge':'unremoved','synthetic_time':0};p.write(work/'CASE_SPEC.json',spec)
 text=p.previous.prior.prm_for(spec).replace('./libarcana_g45.so','./libarcana_g45.so, ./libarcana_g47.so').replace('set Remove nullspace = net rotation','set Remove nullspace = ');text=re.sub(r'(?m)^(\s*set List of postprocessors\s*=).*$',r'\1 velocity statistics, pressure statistics, arcana g47 geometry',text);(work/'input.prm').write_text(text)
 for lib in [plugin,p.previous.PARENT/'plugin_build_NEW02/build/libarcana_g45.release.so']:shutil.copy2(lib,work/lib.name)
 rt=p.previous.PARENT/'native_runtime';argv=['/usr/bin/env','LD_LIBRARY_PATH='+str(rt/'lib'),str(rt/'bin/orterun'),'-np','1','--bind-to','none',str(rt/'bin/aspect-release'),'input.prm']
 r=p.supervise('A',work,argv,p.previous.env(work),cpu=0);p.need(r['exit_code']==0,'GEOMETRY_NATIVE_EXIT');conv=p.previous.prior.native_convergence(work);p.write(work/'NATIVE_CONVERGENCE.json',conv);p.need(conv['screen_pass'],'GEOMETRY_NATIVE_CONVERGENCE');print('G47_GEOMETRY_EXPORT_COMPLETE',work,flush=True)
if __name__=='__main__':case(build())
