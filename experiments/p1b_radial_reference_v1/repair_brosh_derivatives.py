"""Private source-preserving differentiation repair, identical Gibbs potential."""
from pathlib import Path
import json,difflib
from acquire import ROOT,sha
p=ROOT/'runtime/burnman-2.1/burnman/eos/brosh_calphad.py';old=p.read_text()
a=old.index('        dP = 1000.0');b=old.index('        V_qh =',a)
new=old[:a]+'''        # Exact derivative of the same theta(P), using dGamma/dP = X^3/K0b.
        ab2 = 1.0 / (3.0 * params["b"][0] - 1.0)
        K0b = params["K_0"] / (1.0 + params["delta"][0])
        XT2 = 1.0 / (1.0 - ab2 + ab2 * np.sqrt(1.0 + 2.0 * pressure / (3.0 * ab2 * K0b)))
        dthetadP = self._theta(pressure, params) * params["grueneisen_0"] * XT2**3 / params["K_0"]
'''+old[b:]
a=new.index('        dP = 1000.0',new.index('def isothermal_bulk_modulus_reuss'));b=new.index('    def isentropic_bulk_modulus_reuss',a)
new=new[:a]+'''        # Complex-step derivative of that same analytic volume; no subtractive cancellation.
        dVdP = np.imag(self.volume(pressure + 1.0j, temperature, params))
        return -volume / dVdP

'''+new[b:]
(ROOT/'BROSH_DIFFERENTIATION.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='original/brosh_calphad.py',tofile='private/brosh_calphad.py')))
r={'frozen_before_evaluation':True,'reason':'upstream nested 1000Pa finite differences lose compressibility precision at200GPa; failed original qualification retained','method':'analytic dtheta/dP and complex-step dV/dP, same Gibbs potential, no physical parameter changed','before_sha256':sha(p),'unchanged_Gibbs_potential':True,'tolerances_unchanged':True,'patch_sha256':sha(ROOT/'BROSH_DIFFERENTIATION.patch')}
# Store exact candidate file before activation; activation only after commit.
(ROOT/'brosh_calphad_candidate.py').write_text(new);r['candidate_sha256']=sha(ROOT/'brosh_calphad_candidate.py')
Path(__file__).with_name('brosh_derivative_addendum.json').write_text(json.dumps(r,indent=2));(ROOT/'brosh_derivative_addendum.json').write_text(json.dumps(r,indent=2))
