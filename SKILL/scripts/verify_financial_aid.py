"""Retrieve source-bound official aid evidence; never infer an award or deadline."""
import argparse,datetime,hashlib,ipaddress,json,pathlib,re,socket,urllib.parse,uuid
import requests
from bs4 import BeautifulSoup
ROOT=pathlib.Path(__file__).resolve().parents[1]
CACHE_ROOT=pathlib.Path.cwd()/'.consultant'/'policies'
REGISTRY={
 'harvard':('college.harvard.edu','https://college.harvard.edu/financial-aid/apply-financial-aid/prospective-students'),
 '哈佛':('college.harvard.edu','https://college.harvard.edu/financial-aid/apply-financial-aid/prospective-students'),
 'harvard college':('college.harvard.edu','https://college.harvard.edu/financial-aid/apply-financial-aid/prospective-students'),
 'harvard university':('college.harvard.edu','https://college.harvard.edu/financial-aid/apply-financial-aid/prospective-students'),
 'yale':('finaid.yale.edu','https://finaid.yale.edu/apply/prospective'),
 'yale university':('finaid.yale.edu','https://finaid.yale.edu/apply/prospective'),
 '耶鲁':('finaid.yale.edu','https://finaid.yale.edu/apply/prospective')}

def safe_url(url,domain):
    u=urllib.parse.urlsplit(url);host=(u.hostname or '').lower();domain=domain.lower().strip('.')
    if u.scheme!='https' or u.username or u.password or u.port not in (None,443) or not(host==domain or host.endswith('.'+domain)):
        raise ValueError('URL must be HTTPS on the verified official domain')
    addresses=socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(x[4][0]).is_global for x in addresses):raise ValueError('Official source must resolve to public addresses')

def lookup(school,entry_year,level,applicant,round_name='',url=None,domain=None):
    fields={'school':school,'entry_year':entry_year,'level':level,'applicant':applicant,'round':round_name}
    if not all(fields.get(k) for k in ['school','entry_year','level','applicant']):return {'status':'clarification_required','request':fields,'missing':[k for k in ['school','entry_year','level','applicant'] if not fields[k]]}
    if level!='undergraduate':return {'status':'official_source_required','request':fields,'reason':'The configured pages apply to undergraduate applicants; locate an official page for this program.'}
    if not url:
        match=REGISTRY.get(school.lower().strip())
        if not match:return {'status':'official_source_required','request':fields,'reason':'Search the named institution official site, verify ownership, then provide official URL and domain. Do not use a guessed URL or third-party summary.'}
        domain,url=match
    if not domain:return {'status':'official_domain_required','request':fields}
    original=url
    for redirect in range(5):
        safe_url(url,domain);response=requests.get(url,timeout=30,allow_redirects=False,headers={'User-Agent':'EducationConsultantSourceCheck/1.0'})
        if response.is_redirect:url=urllib.parse.urljoin(url,response.headers['Location']);continue
        response.raise_for_status();break
    else:raise ValueError('Too many redirects')
    if 'text/html' not in response.headers.get('Content-Type',''):return {'status':'needs_document_reader','request':fields,'url':url,'content_type':response.headers.get('Content-Type')}
    response.encoding=response.apparent_encoding or 'utf8';soup=BeautifulSoup(response.text,'html.parser')
    notices=[]
    for tag in soup.select('[role="alert"], .alert, [data-alert-type], .announcement'):
        notice=tag.get_text(' ',strip=True)
        if re.search(r'financial|aid|CSS Profile|IDOC|deadline|applicant',notice,re.I) and notice not in notices:
            notices.append(notice)
    main=soup.find('main') or soup.find('article') or soup
    for tag in main.find_all(['script','style','nav','footer','header','noscript']):tag.decompose()
    text=('Site notices:\n'+'\n'.join(notices)+'\n\n' if notices else '')+main.get_text('\n',strip=True)
    year_pattern=re.compile(r'(?<!\d)'+str(entry_year)+r'\s*[-–—/]\s*(?:'+str(entry_year+1)+'|'+str((entry_year+1)%100).zfill(2)+r')(?!\d)')
    years=[t for t in main.find_all(['h1','h2','h3','h4','p','li']) if year_pattern.search(t.get_text(' ',strip=True))]
    year_evidence=[]
    for tag in years:
        t=tag.get_text(' ',strip=True)
        if len(t)<800 and re.search(r'academic|school year|instructions|year',t,re.I) and t not in year_evidence:year_evidence.append(t)
    tables=[]
    for table in main.find_all('table'):
        rows=[[c.get_text(' ',strip=True) for c in tr.find_all(['th','td'])] for tr in table.find_all('tr')]
        caption=table.find('caption');caption=caption.get_text(' ',strip=True) if caption else ''
        if re.search(r'deadline|november|february|march|january|december|april',caption+' '+str(rows),re.I):tables.append({'caption':caption,'rows':rows})
    blocks=[]
    for tag in main.find_all(['h2','h3','h4','p','li']):
        t=tag.get_text(' ',strip=True)
        if 5<len(t)<1200 and re.search(r'deadline|international|citizens|nationality|financial need|merit',t,re.I) and t not in blocks:blocks.append(t)
    checked=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds');digest=hashlib.sha256(text.encode()).hexdigest()
    archive=CACHE_ROOT;archive.mkdir(parents=True,exist_ok=True)
    cache=uuid.uuid4().hex[:20];(archive/(cache+'.txt')).write_text(text,encoding='utf8',newline='\n')
    result={'status':'official_page_with_matching_academic_year' if year_evidence else 'year_unconfirmed','request':fields,'source_url':url,'requested_url':original,'official_domain':domain,'checked_at_utc':checked,'source_sha256':digest,'academic_year_evidence':year_evidence,'deadline_tables':tables,'official_text_blocks':blocks,'site_notices':notices,'source_text_file':str((archive/(cache+'.txt')).resolve()),'limits':['This is source evidence, not a personal aid award or eligibility determination.','Match applicant category and application round before selecting a date.','Do not turn a month/day without a year into a fully dated deadline.','If the academic year is unconfirmed, do not present dates as applicable to the requested entry year.','Page-level year evidence does not rule out stale or conflicting sections; retain conflicts.','Notice extraction is heuristic; inspect the whole official page for exceptions and updates.']}
    (archive/(cache+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');return result

if __name__=='__main__':
    import sys;sys.stdout.reconfigure(encoding='utf8');p=argparse.ArgumentParser();p.add_argument('--school');p.add_argument('--entry-year',type=int);p.add_argument('--level');p.add_argument('--applicant');p.add_argument('--round',default='');p.add_argument('--official-url');p.add_argument('--official-domain');a=p.parse_args()
    try:result=lookup(a.school,a.entry_year,a.level,a.applicant,a.round,a.official_url,a.official_domain)
    except (ValueError,requests.RequestException,OSError) as e:result={'status':'retrieval_failed','reason':str(e),'policy_verified':False}
    print(json.dumps(result,ensure_ascii=False,indent=2))
