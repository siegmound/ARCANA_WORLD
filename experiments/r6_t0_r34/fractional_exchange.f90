program fractional_exchange
  use iso_fortran_env, only: real64, iostat_end
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  implicit none
  integer :: input, output, status, owner, quantity, air
  real(real64) :: area(3), stock(3,2), rate(2,2), next(3,2), applied(2,2), dt, request
  character(1024) :: source, result
  air = 3
  call get_command_argument(1, source)
  call get_command_argument(2, result)
  open(newunit=input, file=source, access='stream', form='unformatted', status='old')
  open(newunit=output, file=result, access='stream', form='unformatted', status='new')
  do
    read(input, iostat=status) area, stock, rate, dt
    if (status == iostat_end) exit
    if (status /= 0) stop 2
    if (.not. all(ieee_is_finite(area)) .or. .not. all(ieee_is_finite(stock))) stop 3
    if (.not. all(ieee_is_finite(rate)) .or. .not. ieee_is_finite(dt)) stop 3
    if (any(area < 0) .or. any(stock < 0) .or. dt <= 0) stop 3
    if (abs(sum(area(1:2)) - area(air)) > 1e-5_real64 * area(air)) stop 4
    next = stock
    applied = 0
    do owner=1,2
      if (area(owner) == 0) then
        if (any(rate(owner,:) /= 0) .or. any(stock(owner,:) /= 0)) stop 5
        cycle
      end if
      do quantity=1,2
        request = rate(owner,quantity)*area(owner)*dt
        if (request >= 0) then
          applied(owner,quantity) = min(request, next(owner,quantity))
        else
          applied(owner,quantity) = -min(-request, next(air,quantity))
        end if
        next(owner,quantity) = next(owner,quantity)-applied(owner,quantity)
        next(air,quantity) = next(air,quantity)+applied(owner,quantity)
      end do
    end do
    write(output) next, applied
  end do
  close(input)
  close(output)
end program fractional_exchange
