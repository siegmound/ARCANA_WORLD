# G47: coordinate frames, mapped traces and the boundary prerequisite

Authority: new bounded synthetic diagnostic; not a repair of historical G45/G46.

The actual pinned ASPECT deployment uses cached degree-four polynomial geometry
and Cartesian Q2 velocity. Native interpolation already applies hanging-node
constraints. The retained G46 positive low-energy strain eigenvalues are not
zero modes of the full saddle operator. No gauge admission is inferred from them.

## Reference pairing adjudication

The exporter records both cell-local vertex incidence and native FEFaceValues
reference quadrature. The latter is already oriented into the global face frame.
Applying the local vertex D4 map again initially paired different reference
locations, including on conforming interfaces. That checker failure is retained.
The corrected evaluator uses the unique equality of the *reference* UV arrays
inside each topology-selected CellId/face/subface pair to undo the extra map.
It never chooses a match by physical distance, velocity, normals or residuals.
The incidence permutation is independently checked against global vertex IDs;
quadrature bijection and complete per-face coverage are separately required.
Normals, Jacobians and actual fields are transported with their original point.
The conforming interfaces are a positive independent control; their physical
positions agree at roundoff. Native coarse/child restrictions still have gaps
and unequal opposite surface-measure vectors. Agreement of the evaluated native
velocity in reference coordinates is not a proof of a physically conforming
trace space across a gap. This invalidates a simple quadrature-only diagnosis.
No native solver quadrature was changed by the diagnostic orders 3,5,7.

## Nested polynomial candidate and exact rigid motions

For a root map F of degree one and strict child restrictions F composed with an
affine refinement map, geometry traces coincide by construction. Cartesian
coordinates and rotations u=omega cross x are representable in Q1 subset Q2;
their exact Cartesian symmetric gradient and divergence vanish. This does not
imply membership in the mechanically constrained velocity space.

For each axis e_i the no-normal boundary condition requires
(e_i cross x) dot n = e_i dot (x cross n) = 0.
All three require x cross n=0 pointwise. The actual root-Q1 mapped boundary
export has a large nonzero cross product, so this candidate cannot supply the
three tangent rigid modes with the existing geometric no-normal boundary.
The evaluator measures this before any candidate solve. Its root-boundary
shape error is also explicitly reported; nesting alone is no spherical-accuracy
certificate. Reject this *specific* candidate, not every possible FE formulation.

An exact spherical map with a compatible velocity pullback/enrichment or a
variational boundary method requires a fully specified new discrete formulation:
spaces, quadrature, H, mechanical C/lift, boundary work/reaction and convergence.
The old Cartesian Q2 provider does not establish that formulation. Substituting
radial normals only in flux or forces would change the problem inconsistently.
That second family remains design-blocked rather than receiving surrogate tests.
A consistent non-null operator with near-null preconditioning is another future
option; it is not an exact gauge and cannot retrospectively pass G46.

## Stopping decision

The native AMR pair gate and nested-candidate mechanical prerequisite fail.
Do not spend the 24-case ceiling on rank/convergence matrices, full saddle gauges
or altered datum solves after these failures. G46 original momentum, pressure
and raw velocity-rank failures remain unchanged. The prior uniform bounded
restart remains qualified only in its own formulation; no geometry-variant
restart is claimed. New negatives mutate the real exported artifacts through
the production evaluator. Prior H/C/MPI negatives are reused only in their
unchanged G46 checker scope, not as new MPI geometry qualification.
