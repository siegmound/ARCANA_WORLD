from run import *
extra=[(12,1,n,1,0,0,t,shift,speed,1.) for n in (257,513) for t in (.1,.01) for shift,speed in [(.5,1),(.5,0),(1,0),(1.25,0),(1.5,0)]]
extra+=[(.01,10,n,1,0,0,.01,shift,speed,1.5) for n in (65,129,257) for shift,speed in [(1.25,1),(1.5,0)]]
extra+=[(12,1,1025,1,0,0,.01,shift,0,1.) for shift in (1,1.25,1.5)]
if __name__=='__main__':execute(extra,300,'refine.csv')
