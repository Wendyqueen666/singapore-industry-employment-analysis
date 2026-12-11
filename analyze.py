"""Observed employment series plus data-calibrated three-scenario forecasts.
No assumed project budget, target output, investment realization or local share.
Forecasts are model estimates, not observed or policy-caused new jobs.
"""
from pathlib import Path
import json,math,statistics as st,hashlib
P=Path(__file__).resolve().parent;O=P/'results';O.mkdir(exist_ok=True)
f=P/'raw/employment_ui_rows.json';rows=json.loads(f.read_text());years=list(range(2025,1999,-1))
series={r[0]:dict(zip(years,map(int,r[1:]))) for r in rows}
assert all(len(x)==26 and all(v>0 for v in x.values()) for x in series.values())
for y in years:assert sum(v[y] for k,v in series.items() if k!='Total Manufacturing')==series['Total Manufacturing'][y]
methods=['Persistence','Mean log growth','Median log growth']
def predict(d,year,method):
 # Use only years strictly before the target. Never inspect target/future levels.
 past=sorted(y for y in d if y<year);assert past[-1]==year-1
 diffs=[math.log(d[y]/d[y-1]) for y in past[1:]][-10:]
 g=0 if method=='Persistence' else (st.mean(diffs) if method=='Mean log growth' else st.median(diffs))
 return d[year-1]*math.exp(g)
def quantile(vals,q):
 a=sorted(vals);pos=(len(a)-1)*q;i=int(pos);t=pos-i
 return a[i]*(1-t)+a[min(i+1,len(a)-1)]*t
model_selection=[];backtests=[];out=[]
for sector,d in series.items():
 if sector=='Total Manufacturing':continue
 trials=[]
 for method in methods:
  errors=[abs(predict(d,y,method)-d[y])/d[y] for y in range(2010,2018)]
  trials.append({'sector':sector,'method':method,'selection_2010_2017_MAPE':st.mean(errors),'N_selection_years':len(errors)})
 model_selection.extend(trials);selected=min(trials,key=lambda x:x['selection_2010_2017_MAPE'])['method']
 residuals=[]
 for y in range(2018,2025):
  pred=predict(d,y,selected);e=math.log(d[y]/pred);residuals.append(e)
  backtests.append({'sector':sector,'year':y,'method':selected,'predicted':pred,'observed':d[y],'log_error':e,'absolute_percentage_error':abs(pred-d[y])/d[y]})
 qs=[quantile(residuals,q) for q in [.1,.5,.9]]
 p25=predict(d,2025,selected);v25=[p25*math.exp(q) for q in qs]
 p26=predict(d,2026,selected);v26=[p26*math.exp(q) for q in qs]
 # Strict temporal isolation check: changing the target/future values has no effect.
 changed={**d,2025:d[2025]*2,2026:999999}
 assert math.isclose(predict(changed,2025,selected),p25,rel_tol=1e-12)
 assert v26[0]<=v26[1]<=v26[2]
 out.append({'sector':sector,'selected_method':selected,'selection_MAPE':min(x['selection_2010_2017_MAPE'] for x in trials),'calibration_MAPE_2018_2024':st.mean(x['absolute_percentage_error'] for x in backtests if x['sector']==sector),'calibration_N':len(residuals),'log_error_quantiles_P10_P50_P90':qs,'observed_2024':d[2024],'observed_2025_preliminary':d[2025],'holdout_2025_point_forecast':p25,'holdout_2025_P10':v25[0],'holdout_2025_P50':v25[1],'holdout_2025_P90':v25[2],'holdout_2025_absolute_percentage_error':abs(p25-d[2025])/d[2025],'holdout_2025_inside_low_high':v25[0]<=d[2025]<=v25[2],'forecast_2026_uncalibrated_point':p26,'forecast_2026_low':v26[0],'forecast_2026_base':v26[1],'forecast_2026_high':v26[2]})
source={'URL':'https://data.gov.sg/datasets/d_bccdf7ae697389c5a7e8c3f9005a7e8c3f9005a852a/view','correct_URL':'https://data.gov.sg/datasets/d_bccdf7ae697389c5a7e8c3f9005a852a/view','table':'SingStat M355151, Principal Statistics of Manufacturing by Industry Cluster - Employment, Annual','source':'Singapore Economic Development Board, via SingStat/data.gov.sg','last_updated':'2026-11-19','classification':'SSIC 2025','years':'2000-2025','preliminary_year':2025,'extraction':'Browser-rendered official data explorer, three pages. Saved numeric rows in original descending-year order. Six cluster rows and published total. No original downloadable CSV could be retrieved by API; saved UI extraction, not original CSV.','extract_sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
source['URL']=source.pop('correct_URL')
summary={'prepared':'2026-12-12','source':source,'scope':'Singapore, six manufacturing clusters; forecasting all reported employment, not resident-only jobs','model_selection':model_selection,'backtest_2018_2024':backtests,'forecast_results':out,'checks':{'all_26_years_cluster_sums_match_official_total':True,'all_series_positive_complete':True,'forecast_has_no_target_year_leakage':True,'all_low_base_high_ordered':True,'all_passed':True},'mean_holdout_2025_APE':st.mean(x['holdout_2025_absolute_percentage_error'] for x in out),'holdout_2025_low_high_count':sum(x['holdout_2025_inside_low_high'] for x in out),'limits':'Retrospective tests use the 2026 revised statistical vintage, not unrevised real-time releases. Seven calibration errors per sector only. Quantiles are empirical reference scenarios, not guaranteed predictive coverage or observed outcomes. 2026 forecasts use 2025 preliminary input; no policy impact or new jobs forecast is identified.'}
(O/'forecast_analysis.json').write_text(json.dumps(summary,indent=2));(O/'model_selection.json').write_text(json.dumps(model_selection,indent=2));(O/'backtests.json').write_text(json.dumps(backtests,indent=2));(O/'forecast_results.json').write_text(json.dumps(out,indent=2))
print(json.dumps({'results':out,'mean_holdout_2025_APE':summary['mean_holdout_2025_APE'],'holdout_count':summary['holdout_2025_low_high_count']},indent=2))
