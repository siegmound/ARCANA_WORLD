program xios_abi
  use xios, only : xios_send_field
  use iso_fortran_env, only : real32, real64
  implicit none
  real(real32), parameter :: slab(1,1) = 0._real32
  real(real64), parameter :: volume(1,1,1) = 0._real64
  ! The compiled call sites test the same overloads as NEMO. XIOS is not called
  ! by the coupon since no context has been registered.
  if (command_argument_count() > 0) then
    call xios_send_field('real32', slab, 0)
    call xios_send_field('real32', slab)
    call xios_send_field('real64', volume, 0)
    call xios_send_field('real64', volume)
  end if
end program
