from run import *
extra=[(k,rh,n,1,0,0,.01,shift,speed,1.) for k,rh in cases for n in (65,129) for shift in (.5,1,1.25,1.5) for speed in (1,0)]
if __name__=='__main__':execute(extra,200,'stress.csv')
