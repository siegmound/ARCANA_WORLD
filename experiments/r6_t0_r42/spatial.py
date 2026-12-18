"""Conservative SOURCE triangular refinement transfer coupon on actual R41 support."""
from run_r41 import *
from arcana_worldsim.r6.identity import content_hash
from arcana_worldsim.r6.hierarchical_refinement import subdivide_parent_cells
def area(a,b,c):
    return 2*np.arctan2(np.abs(np.sum(a*np.cross(b,c),axis=-1)),1+np.sum(a*b,axis=-1)+np.sum(b*c,axis=-1)+np.sum(c*a,axis=-1))
def arc(a,b):
    return np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),np.sum(a*b,axis=-1))
def main(parent,r41,out):
    model=Centennial(parent/"phase_reference",parent/"prestress_volume16")
    c=model.m.columns;rows=read(r41/"result.json")["checkpoints"]
    ref=rows[-1]["payloads"]["nominal"];s=recover(r41/"payloads"/ref["file"],ref)
    radial=s["geo"]["radial"];faces=c.faces
    # Select actual deformation hotspots, and compare them to the complete base support.
    _,base_face,_=c.geometry(c.zero)
    change=np.abs(s["geo"]["face"]/base_face-1)
    selected=np.argsort(change)[-512:]
    triangles=radial[faces[selected]]
    a,b,d=triangles.transpose(1,0,2)
    mid=lambda x,y:(x+y)/np.linalg.norm(x+y,axis=1)[:,None]
    ab,bd,da=mid(a,b),mid(b,d),mid(d,a)
    children=np.stack((area(a,ab,da),area(ab,b,bd),area(da,bd,d),area(ab,bd,da)),axis=1)
    parent_area=area(a,b,d)
    fractions=children/parent_area[:,None]
    # Ownership follows the parent support; child inventories are numerical
    # prolongation witnesses only, never registered as physical history.
    nodal_ref=np.asarray(c.omega0,float);face0=np.asarray(base_face,float)
    weights=face0[:,None]/(3*nodal_ref[faces])
    stock=np.stack((np.asarray(c.rc*c.cstock,float),np.asarray(c.rm*c.mstock,float)),axis=1)
    masses=np.sum(weights[:,:,None]*stock[faces],axis=1)[selected]
    transferred=fractions[:,:,None]*masses[:,None,:]
    error=np.max(abs(transferred.sum(axis=1)/masses-1))
    edge_errors=[]
    for x,y,z in ((a,b,ab),(b,d,bd),(d,a,da)):
        edge_errors.append(float(np.max(abs((arc(x,z)+arc(z,y))/arc(x,y)-1))))
    # Coarse-fine flux partition with actual edge lengths and signed fixture
    # flux. Interior child flux cancels pairwise under opposite ownership.
    flux=np.linspace(-1,1,len(selected));split=np.stack((arc(a,ab),arc(ab,b)),axis=1)/arc(a,b)[:,None]
    flux_error=float(np.max(abs(np.sum(split*flux[:,None],axis=1)-flux)))
    assert max(error,np.max(abs(fractions.sum(axis=1)-1)),max(edge_errors),flux_error)<1e-12
    source_ids=[{"parent_face":int(i),"plate":int(c.mesh.triangle_plate_id[i]),"children":[content_hash({"source":c.mesh.normalized_sha256,"parent_face":int(i),"subdivision":2,"child":j}) for j in range(4)]} for i in selected]
    # Reuse the governed parent-grid child identity contract for future consumers.
    ll=c.ll[faces[selected[0],0]];row=min(179,max(0,int(np.floor(ll[0]+90))));col=min(359,max(0,int(np.floor(ll[1]+180))))
    hierarchy=subdivide_parent_cells(parent_cell_ids=(f"R6G1D-R{row:03}-C{col:03}",),subdivision_factor=2,request_scope="R42 actual checkpoint support geometry")
    write(out,{"verdict":"PASS_CONSERVATIVE_TRANSFER_COUPON","parent_checkpoint":rows[-1]["checkpoint"],"SOURCE_mesh_sha256":c.mesh.normalized_sha256,"base_triangles":len(faces),"selective_parent_faces":len(selected),"selective_child_faces":4*len(selected),"mixed_face_count":len(faces)+3*len(selected),"max_parent_area_relative":float(np.max(abs(fractions.sum(axis=1)-1))),"max_stock_relative":float(error),"max_coarse_fine_arc_relative":max(edge_errors),"coarse_fine_signed_flux_error":flux_error,"ownership":"all child faces inherit parent owner and support ID; no high-resolution physics assigned","governed_geographic_child_ids":[x.to_dict() for x in hierarchy],"selected_support":source_ids,"physical_child_state":"UNKNOWN","native_adaptive_solve":"NOT_ADMITTED","base_max_area_relative_change":float(change.max()),"selected_min_area_relative_change":float(change[selected].min())})
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
