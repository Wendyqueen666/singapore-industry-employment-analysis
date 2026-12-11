"""Observed official manufacturing statistics only; no scenarios or assumed drivers.
Source: MTI Economic Survey of Singapore 2024, Table A8.2 (2023), PDF page 50.
Extraction: PyMuPDF. Numerical analysis: Python standard library.
"""
from pathlib import Path
import json,hashlib,urllib.request,math,platform
import pymupdf
P=Path(__file__).resolve().parent;R=P/'raw';O=P/'results';R.mkdir(exist_ok=True);O.mkdir(exist_ok=True)
URL='https://isomer-user-content.by.gov.sg/1004/18aad920-80ac-4c23-a55b-00a49fbe0de6/SA_AES2024.pdf'
f=R/'SA_AES2024.pdf'
if not f.exists():
 with urllib.request.urlopen(URL,timeout=60) as response:f.write_bytes(response.read())
sectors=['Electronics','Chemicals','Biomedical Manufacturing','Precision Engineering','Transport Engineering','General Manufacturing Industries']
with pymupdf.open(f) as pdf:
 text=pdf[49].get_text();lines=[x.strip() for x in text.splitlines() if x.strip()]
 (R/'source_table_text.txt').write_text(text)
rows=[]
for sector in [*sectors,'TOTAL MANUFACTURING']:
 i=lines.index(sector);v=[float(x.replace(',','')) for x in lines[i+1:i+11]]
 rows.append({'sector':sector,'employment_persons':int(v[0]),'remuneration_SGD_m':v[2],'output_SGD_m':v[4],'value_added_SGD_m':v[6],'published_remuneration_per_worker_SGD000':v[8],'published_VA_per_worker_SGD000':v[9]})
actuals=rows[:-1];total=rows[-1];bench=[]
for x in actuals:
 b={**x,'value_added_per_worker_SGD':x['value_added_SGD_m']*1e6/x['employment_persons'],'remuneration_per_worker_SGD':x['remuneration_SGD_m']*1e6/x['employment_persons'],'value_added_output_ratio':x['value_added_SGD_m']/x['output_SGD_m'],'employment_output_ratio_workers_per_SGD_m':x['employment_persons']/x['output_SGD_m'],'employment_share':x['employment_persons']/total['employment_persons'],'output_share':x['output_SGD_m']/total['output_SGD_m'],'value_added_share':x['value_added_SGD_m']/total['value_added_SGD_m']}
 assert abs(b['value_added_per_worker_SGD']/1000-x['published_VA_per_worker_SGD000'])<.12
 assert abs(b['remuneration_per_worker_SGD']/1000-x['published_remuneration_per_worker_SGD000'])<.12
 bench.append(b)
checks={}
for k in ['employment_persons','remuneration_SGD_m','output_SGD_m','value_added_SGD_m']:
 delta=sum(x[k] for x in actuals)-total[k];checks[k+'_sum_minus_official_total']=delta
 assert abs(delta)<=(0 if k=='employment_persons' else 3)
for k in ['employment_share','output_share','value_added_share']:assert math.isclose(sum(x[k] for x in bench),1.,abs_tol=1e-12)
# Independent accounting reconciliation, not an inferential regression test.
weighted_prod=sum(x['value_added_per_worker_SGD']*x['employment_share'] for x in bench)
assert math.isclose(weighted_prod,total['value_added_SGD_m']*1e6/total['employment_persons'],rel_tol=1e-12)
weighted_va_ratio=sum(x['value_added_output_ratio']*x['output_share'] for x in bench)
assert math.isclose(weighted_va_ratio,total['value_added_SGD_m']/total['output_SGD_m'],rel_tol=1e-12)
checks.update({'per_worker_values_reconcile_with_published_rounding':True,'shares_sum_to_one':True,'employment_weighted_productivity_matches_total':True,'output_weighted_VA_ratio_matches_total':True,'all_checks_passed':True})
source={'url':URL+'#page=50','title':'Economic Survey of Singapore 2024, Statistical Appendix','table':'A8.2','PDF_page_1based':50,'publisher':'Singapore Ministry of Trade and Industry','underlying_data':'Singapore Economic Development Board','statistics_year':2023,'status':'Published 2023 statistics; no preliminary 2024 values used','classification':'SSIC 2020','money_basis':'Nominal Singapore dollars','sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'file_bytes':f.stat().st_size,'extraction':'Six top-level cluster rows; no double-counting of indented subindustries; 10 numeric cells after each label; visually verified PDF and reconciled totals'}
findings={'highest_value_added_per_worker':max(bench,key=lambda x:x['value_added_per_worker_SGD'])['sector'],'highest_VA_output_ratio':max(bench,key=lambda x:x['value_added_output_ratio'])['sector'],'highest_employment_output_ratio':max(bench,key=lambda x:x['employment_output_ratio_workers_per_SGD_m'])['sector'],'largest_employment':max(bench,key=lambda x:x['employment_persons'])['sector'],'electronics_output_share':bench[0]['output_share'],'electronics_VA_share':bench[0]['value_added_share'],'chemicals_to_general_VA_per_worker_ratio':bench[1]['value_added_per_worker_SGD']/bench[5]['value_added_per_worker_SGD'],'precision_plus_general_employment_share':bench[3]['employment_share']+bench[5]['employment_share']}
result={'prepared':'2026-12-12','title':'Six-Industry Manufacturing Benchmark: Singapore, 2023','type':'Observed official statistics and arithmetic derived indicators only','scope':'Singapore only; six manufacturing clusters; not ASEAN-wide or service sectors','source':source,'observations':actuals,'reported_total':total,'benchmark':bench,'findings':findings,'checks':checks,'runtime':{'python':platform.python_version(),'pymupdf':pymupdf.VersionBind}}
for name,obj in [('benchmark_results',result),('official_observations',actuals),('derived_indicators',bench),('validation',checks)]:
 (O/f'{name}.json').write_text(json.dumps(obj,indent=2))
print(json.dumps({'findings':findings,'checks':checks},indent=2))
