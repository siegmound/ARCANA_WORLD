! Manufactured separately owned water and enthalpy stocks.
! Native atmospheric tendencies are incremented at surfstep.
subroutine arcana_fractional_step
  use surfmod
  implicit none
  real, save :: water(2) = [1.,100.], heat(2) = [1.e6,1.e6]
  real, parameter :: fraction(2)=[.25,.75]
  real :: m, cp, dtstep, w(2), h(2), before(4), oldq, oldt, observedw, observedh
  integer :: io
  dtstep=deltsec2
  m=dp(1)*dsigma(NLEV)/ga
  cp=acpd*max(1.,1.+adv*dq(1,NLEV))
  if (dtstep<=0.or.m<=0.or.cp<=0) stop 81
  before=[water,heat]
  w=min(water,fraction*[1.e-8,2.e-8]*dtstep)
  h=min(heat,fraction*[.1,.2]*dtstep+alv*w)
  oldq=dqdt(1,NLEV)
  oldt=dtdt(1,NLEV)
  dqdt(1,NLEV)=oldq+sum(w)/(m*dtstep)
  dtdt(1,NLEV)=oldt+(sum(h)-alv*sum(w))/(m*cp*dtstep)
  observedw=(dqdt(1,NLEV)-oldq)*m*dtstep
  observedh=(dtdt(1,NLEV)-oldt)*m*cp*dtstep+alv*observedw
  water=water-w
  heat=heat-h
  open(newunit=io,file='r35_fractional.txt',position='append',status='unknown')
  write(io,'(20(es24.16,1x))') dtstep,m,cp,before,water,heat,w,h,observedw,observedh
  close(io)
end subroutine arcana_fractional_step
