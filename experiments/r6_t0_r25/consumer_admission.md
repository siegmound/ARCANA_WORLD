# R25 P3 benchmark and Deep consumer gates

## Common external support

Use the R22 single owned 25 m² wet interface as the common topology definition, with one column on each side and a half-open [0, 60 s) interval. Continue using the R22 transfer identity, orientation from air into ocean, exact signed bookkeeping and zero duplicate postings. The air column uses the same horizontal footprint and its own pressure-level volumes. The ocean column uses its own wet levels, with the top T control volume and surface velocity faces projected to the shared polygon. Freeze corner coordinates in one local Cartesian frame and require overlap area 25 m² and unit coverage on both sides. Start with fixed ownership, no cropped cells, zero lateral/lower exchange and no ice, runoff or imposed external momentum. Use begin/end instantaneous storage after documented native acceptance phases and integrate the shared flux over the interval with the native temporal weights. A changed clock or mask invalidates the pairing and requires a distinct support identity.

| Admission item | Atmosphere endpoint and authority | Ocean endpoint and authority | Required comparison |
| --- | --- | --- | --- |
| Water | Owned layer vapor, suspended liquid and ice kg, surface water flux kg m⁻² s⁻¹, top/lateral terms and endpoint pressure/geometry from atmospheric provider | Independently stored solvent kg, wet m³, SSH in m, top, runoff, ice and advective water terms. NEMO variable volume remains candidate. | Both storage balances and signed transfer in kg from the oriented face and matched clock |
| Dissolved material | Prescribed deposition/source species kg or zero by explicit benchmark authority | Independently stored dissolved species kg and applied source composition, including brine and boundary/advection if enabled | Each species and sum in kg independently of SP or equivalent tracer |
| Energy | Native sensible, latent, radiative and material enthalpy flux W m⁻², endpoint energy J, reference, top flux and phase accounting | Endpoint heat/enthalpy, phase and mechanical energy J and actual surface/boundary terms | Shared reference, same interval, signed integrated terms in J, separately close residuals |
| Momentum and work | Interface traction in Pa, surface velocity or explicit interface-work convention, endpoint momentum kg m s⁻¹ | Native top traction and staggered velocity m s⁻¹, endpoint momentum and noninterface body/boundary impulses | Matched component impulses N s, work J and dissipation partition |
| Identity and topology | Native binary64 endpoint identity, absolute seconds, accepted phase, coverage and owner mask | Same support and an independently recovered native binary64 endpoint at each time | Face overlap, immutable identity, clock, masks and unique transaction id |

The R22 fixture passes its manufactured contract. Its retained six R24 negative cases and byte-identical R25 history recheck exercise mismatch rejection, exact query and lineage. No new native output exists to register. Reading the existing checkpoint recovers distinct raw interval parent IDs and the derived end snapshot, with no eligible refinement anchor. The exact-null regression remains part of the 156-test suite. Physical couple admission is **BLOCKED** by missing endpoint certificates and authority.

## Deep discriminators

| Consumer | Retained evidence | Next discriminating observation and authority |
| --- | --- | --- |
| Dry-solid mantle mechanics | BurnMan SLB2011 local reduced ferrous dry-solid properties | A supported measurement or validated dataset at the first dry-solid compositional/pressure gap with phase identity, density and elastic derivatives at common P–T–X. Local properties alone do not close evolution or latent heat. |
| Hydrous mantle melting | MAGEMin phase capability and Perple_X hydrous fixture, with comparator gaps preserved | Independent equilibrated hydrous melt/solid phase fractions, water partition and enthalpy at one formally supported KLB-1 condition, including iron redox, bulk H₂O, analytical uncertainties and matching reference state. |
| Multicomponent liquid core | Retained Fe/Ni and limited liquid-alloy comparator properties | One independently calibrated coexisting solid/liquid Fe–Ni–light-element point with common Gibbs reference, element partition coefficients and caloric data. This separates pressure-density fit from chemical suitability. |

The retained evidence is **PARTIAL** and physical use is **BLOCKED** by the property-level gaps. Deep has separate canonical authority. Effective core is inactive and M01 has zero executions. No specialist acquisition was initiated.
