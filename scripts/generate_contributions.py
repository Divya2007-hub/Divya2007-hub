"""Render the garden from GitHub's public GraphQL contribution calendar."""
import json, os, sys
from urllib.parse import urlencode
from datetime import date, timedelta, datetime, timezone
from urllib.request import Request, urlopen
from collections import Counter
from generate_animations import (A, save, rect, text, picture, star, move, group,
    mascot, frame, choice, pulse, sparkles, cream, lilac, gold, blush, bg)
USER='Divya2007-hub'
QUERY="""query Cafe($login:String!, $start:DateTime!, $end:DateTime!, $after:String) {
 user(login:$login) {
  contributionsCollection(from:$start,to:$end) {
   contributionCalendar { weeks { contributionDays { date contributionCount } } }
  }
  repositories(first:100,after:$after,privacy:PUBLIC,ownerAffiliations:[OWNER]) {
   pageInfo { hasNextPage endCursor }
   nodes { stargazerCount isFork primaryLanguage {name} }
  }
 }
}"""
def search_count(kind, query):
    url='https://api.github.com/search/'+kind+'?'+urlencode({'q':query,'per_page':1})
    req=Request(url,headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],
                     'Accept':'application/vnd.github+json','User-Agent':'DivyaProfile'})
    with urlopen(req,timeout=40) as response:
        result=json.load(response)
    if result['incomplete_results']:raise ValueError('Incomplete search; preserving last good snapshot')
    return result['total_count']

def collect():
    now=datetime.now(timezone.utc)
    first=now.date()-timedelta(days=364)
    variables=dict(login=USER,start=first.isoformat()+'T00:00:00Z',end=now.strftime('%Y-%m-%dT%H:%M:%SZ'),after=None)
    repos=[]
    while True:
        req=Request('https://api.github.com/graphql',data=json.dumps(dict(query=QUERY,variables=variables)).encode(),
                    headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Content-Type':'application/json','User-Agent':'DivyaProfile'})
        with urlopen(req,timeout=40) as r:
            obj=json.load(r)
        if obj.get('errors'): raise ValueError(obj['errors'])
        user=obj['data']['user']
        collection=user['contributionsCollection']
        page=user['repositories']
        repos.extend(page['nodes'])
        if not page['pageInfo']['hasNextPage']:break
        variables['after']=page['pageInfo']['endCursor']
    counts={d['date']:d['contributionCount'] for w in collection['contributionCalendar']['weeks'] for d in w['contributionDays']}
    days=[counts[(first+timedelta(days=i)).isoformat()] for i in range(365)]
    orig=[r for r in repos if not r['isFork']]
    langs=Counter(r['primaryLanguage']['name'] for r in orig if r['primaryLanguage'])
    prefix=f'author:{USER} is:public '
    span=f'{first.isoformat()}..{now.date().isoformat()}'
    commits=search_count('commits',prefix+'author-date:'+span)
    prs=search_count('issues',prefix+'is:pr created:'+span)
    issues=search_count('issues',prefix+'is:issue created:'+span)
    return dict(end=now.date().isoformat(),days=days,repos=len(repos),languages=dict(langs),
                stars=sum(r['stargazerCount'] for r in orig),commits=commits,
                prs=prs,issues=issues)
def streaks(days):
    run=best=0
    for n in days:
        run=run+1 if n else 0
        best=max(run,best)
    return run,best
def render(d):
    days=d['days']
    if len(days)!=365 or not all(isinstance(n,int) and n>=0 for n in days): raise ValueError('Incomplete calendar')
    end=date.fromisoformat(d['end']); first=end-timedelta(days=364)
    offset=(first.weekday()+1)%7
    current,best=streaks(days)
    stamp=f'{first:%d %b %Y} – {end:%d %b %Y}'
    board=rect(0,0,1100,228,bg,18)+text(32,38,stamp,21,lilac)
    metrics=[('Contributions',sum(days)),('Indexed commits',d.get('commits')),('Pull requests',d.get('prs')),('Issues',d.get('issues')),('Public repos',d['repos']),('Stars earned',d.get('stars')),('Active days',sum(n>0 for n in days)),('Streak / best',f'{current} / {best} d')]
    for i,(name,value) in enumerate(metrics):
        x=32+i%4*267
        y=85+i//4*55
        board+=text(x,y,name,20,lilac)
        board+=text(x+231,y,value if value is not None else '—',24,cream,'end',700)
    board+=rect(32,166,1036,1,'#5e4b7b')
    langs=sorted(d['languages'].items(),key=lambda pair:(-pair[1],pair[0]))
    board+=text(32,205,'Top languages',21,lilac)+text(213,205,'    ·    '.join(f'{k}  {v}' for k,v in langs[:5]),22,cream)
    note='Public search counts for commits, PRs and issues. Languages and stars exclude forks.'
    if any(v is None for _,v in metrics):note+='   —  Awaiting API sync.'
    board+=text(1068,38,'Public activity',21,lilac,'end')
    save('stats/journal.svg',1100,228,board,'GitHub activity '+stamp)
    report=['# GitHub activity',stamp]+[f'- {name} — {v}' for name,v in metrics]
    report+=['','## Public repositories by primary language']+[f'- {k} — {v}' for k,v in langs]
    report+=['',note,'','## Active dates (UTC)']+[f'- {first+timedelta(days=i)} — {n}' for i,n in enumerate(days) if n]
    (A/'stats/summary.md').write_text(chr(10).join(report)+chr(10),encoding='utf8')
    garden(days,first,offset,stamp)

def garden(days,first,offset,stamp):
    b=rect(0,0,1200,360,'#201a33',20)
    b+=text(32,44,'Contribution garden',31,'#faf5ff','start',700)
    colors=['#3b3153','#8057ba','#b48beb','#e9b3ed','#ffda9b']
    b+=text(944,41,'Less',20,lilac,'end')+text(1102,41,'More',20,lilac)
    for index,color in enumerate(colors):
        b+=rect(959+index*27,25,20,20,color,4)
    weeks=Counter()
    last_month=-100
    for i,n in enumerate(days):
        w,r=divmod(i+offset,7)
        day=first+timedelta(days=i)
        x,y=109+w*20,91+r*20
        if day.day==1 and x-last_month>=60 and x<1150:
            b+=text(x,79,day.strftime('%b'),19,lilac)
            last_month=x
        b+=rect(x,y,17,17,colors[min(n,4)],3)
        weeks[w]+=n
    for r,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:
        b+=text(89,106+r*20,label,20,lilac,'end')
    b+=rect(33,334,1134,3,'#514466',1)
    for w,qty in weeks.items():
        if not qty:continue
        h=17+min(12,qty*2)
        flower=rect(-1.5,0,3,h,'#8ccdaf')+rect(-7,9,6,4,'#6bb99b')+rect(1,6,6,4,'#96ddba')
        for dx,dy in [(0,-5),(0,5),(-5,0),(5,0)]:
            flower+=rect(dx-3,dy-3,6,6,blush if qty>3 else lilac,1)
        flower+=rect(-2.5,-2.5,5,5,gold)
        # Small blooms open as the spout crosses each active week.
        t=.04+.88*w/52
        grow=f'<animateTransform attributeName="transform" type="scale" values=".76;.76;1.12;1;1;.76" keyTimes="0;{t};{t+.012};{t+.038};.97;1" dur="22s" repeatCount="indefinite"/>'
        b+=group('<g>'+group(flower,0,-h)+grow+'</g>',117+20*w,334)
    can='<path d="M27 56H17V46H28M44 55L57 42H62" stroke="#a08ce6" stroke-width="5" fill="none"/>'
    can+=rect(24,46,24,20,'#9073cf',3)+rect(23,45,26,4,'#d2baff',1)+rect(28,51,4,11,'#bc9bec')+rect(58,39,7,9,lilac,1)
    pour=move(group(can,-23,-49),'0;8;8;0;0',2,'rotate')
    drops=''
    for j in range(3):
        dot=rect(-1,-2,3,5,'#98e4ff',1)
        drops+=move(dot,f'63 48;{65+j*2} 55;{62+j*3} 69',.56,start=.18*j)
    host=group(mascot('water')+group(pour,23,49)+drops,0,248,1.12)
    walk='<g>'+host+'<animateTransform attributeName="transform" type="translate" values="46 0;46 0;1086 0;1086 0;46 0;46 0" keyTimes="0;.04;.92;.96;.98;1" dur="22s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.94;.96;.98;1" dur="22s" repeatCount="indefinite"/></g>'
    b+=choice(walk,group(mascot('water')+can,46,248,1.12))
    save('animations/garden.svg',1200,360,b,'Contribution garden '+stamp+'. Each flower marks an active week.')
if __name__=='__main__':
    cache=A/'stats/activity.json'
    if '--fetch' in sys.argv:
        record=collect()
        render(record)
        cache.write_text(json.dumps(record,indent=2,sort_keys=True)+'\n',encoding='utf8')
    else:render(json.loads(cache.read_text(encoding='utf8')))
