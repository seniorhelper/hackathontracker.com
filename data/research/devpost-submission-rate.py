import json,re,time,urllib.request,statistics,sys
UA={'User-Agent':'Mozilla/5.0 (research; hackathon stats)'}
def get(u):
    import subprocess; return subprocess.run(["curl","-sL",u],capture_output=True,text=True,encoding="utf8",errors="ignore").stdout
def _old(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf8','ignore')
rows=[];seen=set()
for page in range(25,90):
    d=json.loads(get(f"https://devpost.com/api/hackathons?status[]=ended&order_by=recently-added&page={page}"))
    for h in d['hackathons']:
        if h['registrations_count']<50 or h['url'] in seen or h['invite_only']: continue
        seen.add(h['url'])
        try:
            g=get(h['url'].rstrip('/')+'/project-gallery'); m=re.search(r'of\s*([\d,]+)',re.sub(r'&nbsp;|&ndash;',' ',g.split('pagination-info',1)[1][:200])) if 'pagination-info' in g else None
            n=int(m.group(1).replace(',','')) if m else len(re.findall('gallery-item',g))
        except Exception as e: continue
        amt=re.sub(r'<[^>]+>','',h['prize_amount'] or '')
        rows.append({'title':h['title'],'url':h['url'],'reg':h['registrations_count'],'subs':n,'dates':h['submission_period_dates'],'prize':amt,'online':h['displayed_location']['location']=='Online'})
        time.sleep(1.2)
    if sum(1 for x in rows if x["subs"]>0)>=120: break
json.dump(rows,open('subrate2.json','w'),indent=1)
r=[x['subs']/x['reg'] for x in rows if x['subs']>0]
print(len(rows),'median',round(statistics.median(r)*100,1),'p25',round(statistics.quantiles(r,n=4)[0]*100,1),'p75',round(statistics.quantiles(r,n=4)[2]*100,1))
for k in (True,False):
    rr=[x['subs']/x['reg'] for x in rows if x['subs']>0 and x['online']==k]; print('online' if k else 'inperson',len(rr),round(statistics.median(rr)*100,1) if rr else '-')
print(sum(1 for x in rows if x['subs']==0),'with zero')
print(rows[-1]['dates'],'..',rows[0]['dates'])
