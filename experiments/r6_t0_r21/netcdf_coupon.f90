program parallel_netcdf
  use mpi
  use netcdf
  implicit none
  integer :: ierr, rank, n, dim, var, i, values(2)
  call MPI_Init(ierr)
  call MPI_Comm_rank(MPI_COMM_WORLD, rank, ierr)
  print *, rank, 'create_par'
  call ck(nf90_create_par('/tmp/r21-parallel.nc', ior(nf90_mpiio,nf90_netcdf4), &
                      MPI_COMM_WORLD, MPI_INFO_NULL, n))
  call ck(nf90_def_dim(n, 'rank', 2, dim))
  call ck(nf90_def_var(n, 'v', nf90_int, [dim], var))
  call ck(nf90_enddef(n))
  print *, rank, 'var_par_access'
  call ck(nf90_var_par_access(n, var, nf90_collective))
  call ck(nf90_put_var(n, var, [rank + 11], start=[rank+1]))
  call ck(nf90_close(n))
  print *, rank, 'open_par'
  call ck(nf90_open_par('/tmp/r21-parallel.nc', ior(nf90_nowrite,nf90_mpiio), MPI_COMM_WORLD, MPI_INFO_NULL, n))
  call ck(nf90_inq_varid(n, 'v', var))
  call ck(nf90_get_var(n, var, values))
  if (any(values /= [11,12])) call MPI_Abort(MPI_COMM_WORLD, 8, i)
  call ck(nf90_close(n))
  call MPI_Finalize(ierr)
contains
  subroutine ck(status)
    integer, intent(in) :: status
    if (status /= nf90_noerr) then
      print *, trim(nf90_strerror(status))
      call MPI_Abort(MPI_COMM_WORLD, 9, ierr)
    end if
  end subroutine
end program
