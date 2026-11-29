from base import *
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen,Request
private=ROOT.parent.parent.parent/'ARCANA_P1R3_SOURCE_REVIEW_NEW01'
private.mkdir(exist_ok=False)
urls={
'ad_hit.json':'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI%3A10.1126%2Fsciadv.adu1998&format=json',
'ad.xml':'https://www.ebi.ac.uk/europepmc/webservices/rest/MED/40455715/fullTextXML',
'ad_full.xml':'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12136027/fullTextXML',
'ad_sup.zip':'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12136027/supplementaryFiles',
'ad_sup.pdf':'https://www.science.org/doi/suppl/10.1126/sciadv.adu1998/suppl_file/sciadv.adu1998_sm.pdf',
'liu.pdf':'https://thesis.caltech.edu/17370/6/Weiyi_Liu_thesis_embargo.pdf',
'liu_si.docx':'https://agupubs.onlinelibrary.wiley.com/doi/suppl/10.1029/2024JB030419/supinfo/2024JB030419-sup-0001-Supporting%20Information%20SI-S01.docx',
'satyal_si.docx':'https://agupubs.onlinelibrary.wiley.com/doi/suppl/10.1029/2024JB029436/supinfo/2024JB029436-sup-0001-Supporting%20Information%20SI-S01.docx',
'satyal.html':'https://repository.lsu.edu/geo_pubs/2243/',
'liu_registry.json':'https://api.crossref.org/works/10.1029/2024JB030419',
'satyal_registry.json':'https://api.crossref.org/works/10.1029/2024JB029436'}
def get(item):
    name,url=item
    row={'name':name,'url':url,'redistribution':'review local only unless separately cleared'}
    try:
        with urlopen(Request(url,headers={'User-Agent':'ARCANA scientific reproducibility contact'}),timeout=15) as f:
            data=f.read(64*1024*1024+1)
            if len(data)>64*1024*1024:raise ValueError('BYTE_CAP')
            dest=private/name
            dest.write_bytes(data)
            row.update(sha256=sha(dest),bytes=len(data),content_type=f.headers.get('Content-Type'),final_url=f.url)
    except Exception as e:row['error']=repr(e)
    return row
with ThreadPoolExecutor(max_workers=3) as pool:
    report('A_sources.json',list(pool.map(get,urls.items())))
