from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
P=Path(__file__).resolve().parent;r=json.loads((P/'results/benchmark_results.json').read_text());rows=r['benchmark'];total=r['reported_total'];source=r['source']
forecast=json.loads((P/'results/forecast_analysis.json').read_text());forecasts=forecast['forecast_results']
names=['Electronics','Chemicals','Biomedical','Precision eng.','Transport eng.','General mfg.']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,axes=plt.subplots(1,2,figsize=(10,3.1))
for ax,vals,title,color in [(axes[0],[x['employment_share']*100 for x in rows],'Employment share (%)','#233D57'),(axes[1],[x['value_added_per_worker_SGD']/1000 for x in rows],'Value added per worker (S$000)','#BA8A36')]:
 ax.barh(names,vals,color=color);ax.invert_yaxis();ax.set_title(title,loc='left',fontweight='bold');ax.set_xlim(0,max(vals)*1.24)
 for i,v in enumerate(vals):ax.text(v+max(vals)*.025,i,f'{v:.1f}',va='center',fontsize=9)
 ax.tick_params(axis='both',length=0)
fig.tight_layout();fig.savefig(P/'results/industry_comparison.png',dpi=220);plt.close(fig)
doc=Document();s=doc.sections[0];s.page_width=Inches(8.5);s.page_height=Inches(11)
s.top_margin=s.bottom_margin=s.left_margin=s.right_margin=Inches(1)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','List Bullet']:
 st=doc.styles[name];st.font.name='Times New Roman';st.font.size=Pt(12);st.font.color.rgb=RGBColor(0,0,0)
 st.paragraph_format.space_after=Pt(6);st.paragraph_format.line_spacing=1.1
 fonts=st.element.get_or_add_rPr().rFonts;fonts.set(qn('w:eastAsia'),'Times New Roman')
 for key in list(fonts.attrib):
  if key.endswith('Theme'):del fonts.attrib[key]
doc.styles['Title'].font.size=Pt(18);doc.styles['Heading 1'].font.size=Pt(14)
for b in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):b.set(qn('w:val'),'nil')
# Native page-number footer.
p=s.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
run=p.add_run('Supplementary public-data analysis  /  ');run.font.size=Pt(9)
f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');p._p.append(f)
def p(text,size=None):
 x=doc.add_paragraph(text)
 if size:
  for y in x.runs:y.font.size=Pt(size)
 return x
def h(text):doc.add_paragraph(text,'Heading 1')
def link(par,label,url):
 e=OxmlElement('w:hyperlink');rid=par.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True);e.set(qn('r:id'),rid)
 rr=OxmlElement('w:r');props=OxmlElement('w:rPr');co=OxmlElement('w:color');co.set(qn('w:val'),'205E83');props.append(co);rr.append(props);tx=OxmlElement('w:t');tx.text=label;rr.append(tx);e.append(rr);par._p.append(e)
def table(headers,data,widths,prose=False):
 t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for col,w in zip(t.columns,widths):col.width=Inches(w)
 for i,v in enumerate(headers):t.rows[0].cells[i].text=v
 for vals in data:
  cells=t.add_row().cells
  for i,v in enumerate(vals):cells[i].text=str(v)
 for ri,row in enumerate(t.rows):
  for ci,c in enumerate(row.cells):
   c.width=Inches(widths[ci]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   tc=c._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
   for side in ['top','bottom','left','right']:
    e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');b.append(e)
   tc.append(b)
   if ri==0:
    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'EAEAEA');tc.append(shade)
   for par in c.paragraphs:
    par.paragraph_format.space_before=Pt(4);par.paragraph_format.space_after=Pt(4);par.paragraph_format.line_spacing=1
    par.alignment=WD_ALIGN_PARAGRAPH.LEFT if ci==0 or prose else WD_ALIGN_PARAGRAPH.RIGHT
    for run in par.runs:run.font.name='Times New Roman';run.font.size=Pt(10);run.bold=ri==0
  row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
 t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
 return t
short=lambda x:x.replace('General Manufacturing Industries','General manufacturing').replace('Biomedical Manufacturing','Biomedical manufacturing')

doc.add_paragraph('Industry Benchmarks and Employment Forecasts','Title')
p('Singapore manufacturing  /  Official data and calibrated forecasts',11)
p('Prepared December 12, 2026. Supplementary public-data analysis. Observations, arithmetic comparisons and model-based employment forecasts are labeled separately. No historical internship completion or client adoption is claimed.',10)
h('Purpose and main finding')
p('This analysis compares six manufacturing clusters using a common official statistical source. It separates economic scale, employment intensity and value added per worker. These measures reveal different industrial-policy trade-offs; they do not identify a universally preferred sector or estimate the impact of public incentives.')
h('1. Official observations')
par=p('Source: ');link(par,'Singapore MTI, Economic Survey of Singapore 2024, Statistical Appendix, Table A8.2',source['url']);par.add_run('. Underlying statistics: Singapore Economic Development Board. The observations refer to 2023 and use SSIC 2020. All monetary amounts below are current Singapore dollars, in millions.')
data=[[short(x['sector']),f"{x['employment_persons']:,}",f"{x['output_SGD_m']:,.0f}",f"{x['value_added_SGD_m']:,.0f}",f"{x['remuneration_SGD_m']:,.0f}"] for x in rows]
data.append(['Published total',f"{total['employment_persons']:,}",f"{total['output_SGD_m']:,.0f}",f"{total['value_added_SGD_m']:,.0f}",f"{total['remuneration_SGD_m']:,.0f}"])
table(['Industry cluster','Employment\n(persons)','Output\n(S$m)','Value added\n(S$m)','Remuneration\n(S$m)'],data,[2.05,1.05,1.10,1.10,1.20])
p('Employment, output and value-added cluster sums reconcile exactly to the published totals. Remuneration differs by S$1 million because published cluster amounts are rounded. Remuneration is reported as a sector aggregate and should not be equated with take-home salary.',10)
h('Coverage and provenance')
p('The six bold top-level cluster rows are used once each. Indented subindustries are excluded to avoid double counting. Values are extracted from the native PDF text, visually checked against page 50, and reconciled through Python. No 2024 preliminary estimates are used. The source PDF and its SHA-256 hash accompany the code. Pages 3-4 add forecasts using a separate, newer statistical vintage and classification; these sources are not merged to calculate productivity or employment multipliers.',11)

doc.add_page_break()
doc.add_paragraph('Calculated Industry Indicators','Title')
p('All indicators below are arithmetic transformations of the official observations.',11)
h('2. Productivity, composition and employment intensity')
data=[]
for x in rows:
 data.append([short(x['sector']),f"{x['value_added_per_worker_SGD']/1000:.1f}",f"{100*x['value_added_output_ratio']:.1f}",f"{100*x['employment_share']:.1f}",f"{100*x['value_added_share']:.1f}",f"{x['employment_output_ratio_workers_per_SGD_m']:.3f}"])
table(['Industry cluster','VA / worker\n(S$000)','VA / output\n(%)','Employment share\n(%)','VA share\n(%)','Employment / output\n(persons / S$m)'],data,[1.70,.95,.80,.95,.85,1.25])
p('The employment/output column is an observed sector ratio, not a prediction of jobs created by new output or investment. Value added per worker is a nominal average, not a causal estimate of worker productivity.',10)
doc.add_picture(str(P/'results/industry_comparison.png'),width=Inches(6.5))
p('Figure 1. Calculated from the same 2023 official observations; sector labels are abbreviated for readability.',9)
h('Formulas and units')
for text in ['Value added per worker (S$) = value added (S$m) × 1,000,000 ÷ employment (persons).','VA/output (%) = value added ÷ output × 100. Employment/output = persons ÷ output (S$m).','Employment share (%) = cluster employment ÷ total manufacturing employment × 100. VA share is calculated analogously.']:
 p(text,10)
p('Calculated shares use unrounded ratios from the published levels. The original levels are already rounded; extra calculated digits do not add source precision. The charts compare economic scale and averages without combining them into an arbitrary weighted score.',10)

doc.add_page_break()
doc.add_paragraph('Employment Forecasting Method','Title')
p('Observed history: 2000-2025. Model estimates: one-year-ahead employment in 2026.',11)
h('3. Official history and temporal validation')
par=p('Employment source: ');link(par,'SingStat / data.gov.sg annual employment by manufacturing cluster',forecast['source']['URL']);par.add_run('. The dataset was updated November 19, 2026, uses SSIC 2025, and labels 2025 as preliminary. The saved UI extraction contains 26 annual observations for each of six clusters and the published manufacturing total. Cluster sums reconcile for every year.')
p('Vintage distinction: pages 1-2 preserve the archived SSIC 2020 statistics for 2023. The forecasts use the newer SSIC 2025 historical series, which revises some earlier values. In particular, general manufacturing employment for 2023 differs between releases. No productivity ratio combines these vintages.',10)
p('Selection period: 2010-2017, eight rolling one-year predictions per candidate. Each forecast uses only earlier employment values. Three transparent candidates are compared: persistence (previous employment level), mean log-growth drift, and median log-growth drift. Growth models use up to the latest ten historical annual changes. The method with the lowest mean absolute percentage error (MAPE) is fixed separately for each cluster.',11)
p('Calibration period: 2018-2024, seven additional one-year errors per selected method. For each sector, e = log(observed employment / raw forecast). The empirical P10, P50 and P90 of these seven errors define the low, base and high reference outcomes. The final 2026 values equal the raw 2026 prediction multiplied by exp(P10), exp(P50) and exp(P90), respectively. Quantiles use linear interpolation.',11)
table(['Industry','Selected method','Selection MAPE (%)','Calibration MAPE (%)'],[[short(x['sector']),x['selected_method'],f"{100*x['selection_MAPE']:.2f}",f"{100*x['calibration_MAPE_2018_2024']:.2f}"] for x in forecasts],[2.05,1.75,1.35,1.35],prose=False)
p('The 2025 observation is withheld from model choice and calibration, then used as a retrospective check. After this check, 2026 predictions incorporate 2025 preliminary employment. MAPE = mean(|forecast - observed| / observed). These are retrospective tests on the currently revised series, not forecasts reconstructed from real-time historical data releases.',10)

doc.add_page_break()
doc.add_paragraph('Three Employment Reference Scenarios','Title')
p('All entries below are model estimates of total sector employment, not policy-caused new jobs.',11)
h('4. 2026 employment estimates')
table(['Industry','2025 observed (p)','2026 low','2026 base','2026 high'],[[short(x['sector']),f"{x['observed_2025_preliminary']:,}",f"{x['forecast_2026_low']:,.0f}",f"{x['forecast_2026_base']:,.0f}",f"{x['forecast_2026_high']:,.0f}"] for x in forecasts],[2.10,1.10,1.10,1.10,1.10])
p('Units: persons. Low/base/high are empirical forecast-error-calibrated reference values, not observed outcomes, guaranteed percentile probabilities or an official government forecast. Seven calibration errors per sector provide limited information about tail risk. No arbitrary support budget, local-worker share or investment-realization assumption enters this model.',10)
h('5. Retrospective 2025 holdout check')
table(['Industry','Raw forecast for 2025','2025 observed (p)','Absolute error (%)'],[[short(x['sector']),f"{x['holdout_2025_point_forecast']:,.0f}",f"{x['observed_2025_preliminary']:,}",f"{100*x['holdout_2025_absolute_percentage_error']:.2f}"] for x in forecasts],[2.35,1.40,1.40,1.35])
p(f"Mean absolute percentage error across the six raw 2025 point forecasts was {100*forecast['mean_holdout_2025_APE']:.2f}%. The largest sector error was {100*max(x['holdout_2025_absolute_percentage_error'] for x in forecasts):.2f}%. These error figures describe the uncalibrated point forecasts in this table, not the P50-adjusted base scenario above.",11)
p('Policy use: the spread provides an evidence-based reference for workforce-planning uncertainty. It does not establish the number of jobs attributable to an investment incentive, identify occupational skills, or measure fiscal returns. A downturn or structural break beyond the historical sample can produce outcomes outside the displayed range.',11)

doc.add_page_break()
doc.add_paragraph('Evidence and Policy Interpretation','Title')
h('6. Evidence and implications')
implications=[
 ['Chemicals has the highest VA per worker: S$775,272.','Separate value added per worker from workforce scale when defining development objectives. This does not establish that a subsidy to chemicals would raise productivity.'],
 ['General manufacturing has the highest observed employment/output ratio: 3.195 persons per S$1m.','Employment-intensive activities can rank differently from high-VA-per-worker activities. The ratio is descriptive and does not measure marginal hiring.'],
 ['Biomedical manufacturing has the highest VA/output ratio: 39.3%.','Compare the share of production value recorded as sector VA, while keeping ownership and locally retained income as separate unanswered questions.'],
 ['Precision engineering employs 90,727 people, the largest cluster workforce.','Workforce and training planning should consider existing employment scale as well as average value added.'],
 ['Electronics accounts for 40.5% of output and 36.6% of manufacturing VA.','Distinguish scale from concentration when discussing sector priorities. These shares alone do not establish vulnerability or justify diversification.']]
table(['Observed evidence','Implication and boundary'],implications,[2.60,3.90],prose=True)
h('7. Interpretation limits')
p('The benchmark is a one-year comparison for Singapore manufacturing; the employment models use 26 annual observations per sector. It does not cover all ASEAN economies, service sectors, firm-level investment, resident-only employment, full-time equivalents, local procurement, tax expenditures or household welfare. Differences can reflect capital intensity, prices, product mix, ownership and accounting practices; the table cannot isolate those mechanisms.',11)
p('The data do not establish net new jobs, investment-to-output conversion, indirect employment multipliers, causal policy effects or net fiscal returns. The 2026 employment scenarios depend on historical trend persistence and forecast-error stability. They forecast employment levels, not incentive effects. A full incentive evaluation would require project-level costs and a credible counterfactual.',11)
h('8. Reproduction and checks')
p('Run python benchmark_analysis.py, then python analyze.py to recreate the benchmark and forecasting results. The source is downloaded only if absent. The report builder additionally uses python-docx and matplotlib. The accompanying package includes the original PDF, source-table extraction, Python files, machine-readable JSON outputs and software versions.',10)
p('Checks cover cluster-to-total reconciliation, published per-worker rounding, shares summing to 100%, and weighted-average identities. All checks passed. These are accounting and numerical checks, not statistical significance tests.',10)
doc.save(P/'Singapore_Industry_Benchmark_and_Forecasts.docx')
print('Created five-page integrated report')
