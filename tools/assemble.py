import json,re,unicodedata,hashlib
T='/home/claude/vernissage/tools/'
D=json.load(open('/home/claude/work/r7.json')); F=D['files']
W={l.split('|')[0]:l.rstrip('\n').split('|')[1:] for l in open(T+'written.txt')}
O={}
for l in open(T+'overrides.txt'):
    p=l.rstrip('\n').split('|'); O[p[0]]=dict(a.split('=',1) for a in p[1:] if a)
EX={l.strip() for l in open(T+'exclude.txt')}
NORM=[(r'^(Department of Paintings of the Louvre|Louvre Museum storage|Louvre, Paris)$','Louvre, Paris'),(r'New York City$','New York'),(r'Manhattan$','New York'),(r'^Metropolitan Museum','The Metropolitan Museum'),(r'^Tate( Britain)?$','Tate, London'),(r'^Courtauld.*','Courtauld Gallery, London'),(r'^Museum of Fine Arts Boston','Museum of Fine Arts, Boston'),(r'^Museum of Fine Arts, Boston, Boston','Museum of Fine Arts, Boston'),(r'^National Museum of Art, Architecture and Design, Oslo','National Museum, Oslo'),(r'^Pinacoteca Vaticana$|^Vatican Museums$','Vatican Museums, Vatican City'),(r'^National Galleries Scotland','National Galleries of Scotland, Edinburgh'),(r'^Hamburger Kunsthalle$','Hamburger Kunsthalle, Hamburg'),(r'^Imperial War Museum London','Imperial War Museum, London'),(r'^Buffalo.*','Buffalo AKG Art Museum'),(r'^Wallace Collection$','Wallace Collection, London'),(r'^New York Historical$','New York Historical, New York'),(r'^Brancacci Chapel','Brancacci Chapel, Santa Maria del Carmine'),(r', Emilia.*','')]
def slug(s): return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',s.replace('ø','o').replace('’','').replace("'",'')).encode('ascii','ignore').decode().lower()).strip('-')
STY=dict(RE='Renaissance',NR='Northern Renaissance',MA='Mannerism',BA='Baroque',DG='Dutch Golden Age',RO='Rococo',NE='Neoclassicism',RM='Romanticism',HR='Hudson River School',RL='Realism',AC='Academic art',PR='Pre-Raphaelite',IM='Impressionism',PI='Post-Impressionism',SY='Symbolism',AN='Vienna Secession',EX='Expressionism',FA='Fauvism',CU='Cubism and Futurism',AB='Abstract',AM='American modern',EA='East Asia',SA='South Asia',IS='Persian and Ottoman',NA='Self-taught',GO='Gothic and early',MO='Modern and contemporary')
FIX={'L\'Absinthe':'RL','Walk on the Beach':'IM','The Wounded Angel':'SY','Flaming June':'AC','A Friend in Need (Dogs Playing Poker)':'NA','The Librarian (painting)':'MA'}
life=lambda b,d:(f'{b} to {d}' if b and d else f'born {b}' if b else f'died {d}' if d else '')
LX=dict(l.rstrip('\n').split('|',1) for l in open(T+'looks_extra.txt'))
recs=[];warn=[]
def imgf(f): return F.get('File:'+f.replace('_',' '))
for x in D['rows']:
    q=x['q']
    if q in EX: continue
    if q=='The Dance of Life' : continue
    m=x['m']; o=O.get(q,{})
    mus=x['museum'] or ''
    for a,b in NORM: mus=re.sub(a,b,mus)
    g=lambda k,v:o[k] if k in o else v
    num=lambda v:float(v) if v not in('',None) else None
    h,w=num(g('h',m['h'])),num(g('w',m['w']))
    art=g('artist',(m['artist'] or '').split(', ')[0])
    if art=='Giovanni Antonio Canal': art='Canaletto'
    r=dict(id=None,q=q,title=g('title',x['disp']),artist=art,life=g('life',life(m['birth'],m['death'])),date=g('date',m.get('date')),year=m['year'],medium=g('medium',x['medium']),h=h,w=w,museum=g('museum',mus),style=FIX.get(q,x['style']),page=x['page']['title'],modern=x['list']=='modern',look=x['look'] or LX.get(q,''),img=x['img'] if x['list']=='pd' else None,cand=x['cand'],moma=x['wd']['moma'],desc=x['wd']['desc'],t_look=x['t_look'],t_story=x['t_story'],first=x['first'],thin=x['thin'],n=x['len'])
    if not r['year'] and r['date']: r['year']=int(re.search(r'\d{3,4}',r['date'])[0])
    recs.append(r)
for m in json.load(open(T+'manual.json')):
    recs.append(dict(dict(h=None,w=None),**m,id=None,modern=False,cand=[m['img']],moma=[],desc=[],t_look='',t_story='',first='',thin=False,n=30000))
for r in recs:
    q=r['q']; r['hand']=q in W
    if r['hand']: r['about'],r['story']=W[q]
    else: r['about'],r['story']=r['t_look'],r['t_story']
    r['styleName']=STY[r['style']]
    r['id']=slug(r['title'])
from collections import Counter
c=Counter(r['id'] for r in recs)
for r in recs:
    if c[r['id']]>1: r['id']+='-'+slug(r['artist'].split()[-1])
c=Counter(r['id'] for r in recs); print('dup ids',[k for k,v in c.items() if v>1])
for k in('date','medium','museum','artist'): print('missing',k,[r['q'] for r in recs if not r[k]])
pd=[r for r in recs if not r['modern']]; mo=[r for r in recs if r['modern']]
print(len(pd),len(mo)); 
weak=[r['q'] for r in recs if not r['hand'] and (len(r['about'].split())<25 or len(r['story'].split())<25)]
print('weak',len(weak),weak)
json.dump(recs,open('/home/claude/work/r8.json','w'),ensure_ascii=False,indent=0)
