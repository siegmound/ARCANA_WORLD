"""Separate a PRE energy identity from a candidate transient constitutive law."""
import json
from pathlib import Path
import sys

import numpy as np
from numpy.polynomial import Polynomial

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "src"), str(HERE.parent / "r6_t0_r12")]
from arcana_worldsim.r6.pre_orbdata_heat_flow import HWR2, MA_PER_S
from arcana_worldsim.r6.pre_orbdata_thermal_column import LayerMaterial, ocean_column
from gravity import digest, load, sealed

PIN = load(HERE/"thermal_contract.json")
EPS = PIN["analytic_checks"]


def mean_hermite(y0, y1, g0, g1, h):
    return (y0+y1)*.5+h*(g0-g1)/12.


def analytic_rates(model, age, z):
    n = np.arange(1,model.n_modes+1)
    k = n * np.pi / model.zp_m
    rate = -model.kappa*k*k
    ex = np.exp(rate*age*MA_PER_S)
    Tdot = 2*(model.tb_k-model.t0_k)/np.pi * (np.sin(k*z)/n @ (rate*ex))
    qdot = 2*model.k_w_m_k*(model.tb_k-model.t0_k)/model.zp_m*(np.cos(k*z) @ (rate*ex))
    return float(Tdot), float(qdot)


def integrate_layer(layer, args, thickness):
    return float(layer["rho_kg_m3"]*layer["cp_J_kg_K"]*thickness*mean_hermite(*args, thickness))


def run(out, g43, r13):
    a = load(sealed(r13,"resume/static_final/static_audit.json", PIN["inputs"]["R13_manifest"]))
    nodes = {x["node"]:x for x in a["thermal"]["columns"]}
    assert nodes[41955]["declared_PRE_storage_balance_pass"]
    packet = sealed(g43, "T0_THERMAL_SOURCE_PACKET.npz",PIN["inputs"]["G43_manifest"])
    with np.load(packet) as data:
        idx, = np.flatnonzero(data["node_id"] == 38687)
        p = dict(zip(data["pre_fields"],data["pre_records"][idx],strict=True))
        assert data["conditional_node_support"][idx] == "SOURCE_DERIVED_CONDITIONAL"
    assert p["physical_age_present"] and not p["transient_rate_present"]
    assert p["owner_domain_id"]==1 and p["runtime_branch_code"]==3
    age, moho, lab = [float(p[k]) for k in ("physical_age_ma","crust_thickness_m","lab_depth_m")]
    model = HWR2()
    crust,mantle = nodes[38687]["layers"]
    mat = LayerMaterial(crust["conductivity_W_m_K"],crust["rho_kg_m3"],crust["cp_J_kg_K"],crust["heat_W_m3"])
    derived = ocean_column(age_ma=age,crust_m=moho,q_surface=p["surface_heat_flow_w_m2"],crust=mat)
    if abs(lab-model.zp_m)>1e-8 or abs(derived.lab_m-lab)>1e-8:
        raise ValueError("HWR_FIXED_LAB_SCOPE")
    near_top = model.zp_m - 1.
    if any(model.temperature(age,z)>=model.tb_k*np.exp(3e-5*9.82*(z-model.zp_m)/model.cp_j_kg_k)
           for z in (moho, .5*(moho+lab), near_top)):
        raise ValueError("HWR_CAP_CHECK")
    for name,v in (("moho_temperature_k",derived.moho_temperature_k),("lab_temperature_k",derived.lab_temperature_k),
                   ("moho_flux_w_m2",derived.moho_flux_w_m2),("lab_flux_w_m2",derived.lab_flux_w_m2)):
        tol = EPS["temperature_endpoint_K"] if name.endswith("temperature_k") else EPS["flux_endpoint_W_m2"]
        if abs(p[name]-v)>tol:
            raise ValueError(f"PRE_HWR_BOUNDARY:{name}")
    _, q_surface_dot = analytic_rates(model,age,0.)
    T_moho_dot, q_moho_dot = analytic_rates(model,age,moho)
    _, q_lab_dot = analytic_rates(model,age,model.zp_m)
    args = ((0.,T_moho_dot,q_surface_dot/mat.k,q_moho_dot/mat.k),
            (T_moho_dot,0.,q_moho_dot/model.k_w_m_k,q_lab_dot/model.k_w_m_k))
    rows = []
    for part, (y0,y1,g0,g1) in zip((crust,mantle),args,strict=True):
        low,high = part["depth_m"]
        h = high-low
        rate = Polynomial([y0,h*g0,3*(y1-y0)-h*(2*g0+g1),2*(y0-y1)+h*(g0+g1)])
        storage = integrate_layer(part,(y0,y1,g0,g1),h)
        balance = part["steady_residual_W_m2"]
        # HWR homogeneous reference independently satisfies heat diffusion with its own material.
        hwr_residual = []
        q0,q1 = model.depth_flux(age,low),model.depth_flux(age,min(high,model.zp_m))
        for order in EPS["gauss_orders"]:
            x,w = np.polynomial.legendre.leggauss(order)
            s = .5*(x+1)
            check = .5*h * (w @ rate(s))*part["rho_kg_m3"]*part["cp_J_kg_K"]
            if abs(check-storage)>EPS["absolute_energy_closure_W_m2"]:
                raise ValueError("HERMITE_RATE_QUADRATURE")
            hom = .5*h*sum(weight*analytic_rates(model,age,low+h*q)[0] for q,weight in zip(s,w,strict=True))
            hwr_residual.append(float(hom * model.rho_kg_m3*model.cp_j_kg_k-(q1-q0)))
        rows.append(dict(layer=part["layer"], required_storage_PRE_W_m2=balance,HWR_Hermite_age_derivative_storage_W_m2=storage,
                         missing_or_excess_storage_W_m2=balance-storage, isolated_homogeneous_HWR_residual_W_m2=hwr_residual,
                         candidate_storage_matches_PRE=abs(balance-storage)<=EPS["absolute_energy_closure_W_m2"]))
    assert all(abs(x["isolated_homogeneous_HWR_residual_W_m2"][-1])<=EPS["absolute_energy_closure_W_m2"] for x in rows)
    result = dict(node=38687,owner=nodes[38687]["PRE_owner"],age_Ma=age,authored_geometry_copied=True,
                  results=rows,physical_storage_authority=None,physical_time_advanced_s=0,
                  GDH1_load_applied_again=False,PRE_and_isotope_heat_summed=False,
                  source_hashes={key:digest(HERE.parents[1]/key) for key in PIN["authority"]},
                  retained_41955=nodes[41955]["budget_qualification"])
    with out.open("x") as handle:
        json.dump(result,handle,indent=2,allow_nan=False)
        handle.write("\n")


if __name__=="__main__":
    run(*(Path(v) for v in sys.argv[1:]))
