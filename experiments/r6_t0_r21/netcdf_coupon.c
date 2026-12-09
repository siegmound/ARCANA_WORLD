#include <mpi.h>
#include <netcdf.h>
#include <netcdf_par.h>
#include <stdio.h>

static void check(int status, const char *function)
{
    if (status != NC_NOERR) {
        fprintf(stderr, "%s: %s\n", function, nc_strerror(status));
        MPI_Abort(MPI_COMM_WORLD, 9);
    }
}
#define CHECK(expr) check((expr), #expr)

int main(int argc, char **argv)
{
    int rank, ncid, dim, var, ends[2], value;
    size_t index[1];
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    CHECK(nc_create_par("/tmp/r21-parallel-C.nc", NC_NETCDF4 | NC_MPIIO, MPI_COMM_WORLD,
                        MPI_INFO_NULL, &ncid));
    CHECK(nc_def_dim(ncid, "rank", 2, &dim));
    CHECK(nc_def_var(ncid, "v", NC_INT, 1, &dim, &var));
    CHECK(nc_enddef(ncid));
    CHECK(nc_var_par_access(ncid, var, NC_COLLECTIVE));
    index[0] = (size_t)rank;
    value = rank + 11;
    CHECK(nc_put_var1_int(ncid, var, index, &value));
    CHECK(nc_close(ncid));
    CHECK(nc_open_par("/tmp/r21-parallel-C.nc", NC_NOWRITE | NC_MPIIO, MPI_COMM_WORLD,
                      MPI_INFO_NULL, &ncid));
    CHECK(nc_inq_varid(ncid, "v", &var));
    CHECK(nc_get_var_int(ncid, var, ends));
    if (ends[0] != 11 || ends[1] != 12) MPI_Abort(MPI_COMM_WORLD, 8);
    CHECK(nc_close(ncid));
    MPI_Finalize();
    return 0;
}
