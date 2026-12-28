# python3 tools/script_check.py NAME -> scripts/NAME.txt to docs/scripts/NAME.md, plus counts. Exit 1 when the Taglish is off or the episode brief is missing.
import os,re,sys
import oskit   # Mac and Windows
if len(sys.argv)!=2: sys.exit("usage: python3 tools/script_check.py NAME   (reads scripts/NAME.txt)")
N=sys.argv[1]
# formal words nobody says on a couch: word -> what a friend would say
DEEP=dict(p.split(':') for p in "subalit:pero ngunit:pero datapwat:pero sapagkat:kasi dahilan:reason nararapat:dapat kailanman:ever paligsahan:contest katunggali:kalaban tagapanood:viewers manonood:viewers palatuntunan:show kasambahay:housemate paanyaya:invite kaganapan:nangyari suliranin:problem hamon:challenge gawain:task mahusay:magaling maaari:pwede maaaring:pwedeng nais:gusto ibig:gusto lamang:lang marahil:siguro tunay:totoo pagpapasya:decision damdamin:feelings umpisa:start pagkakataon:chance tahanan:bahay batid:alam ukol:about hinggil:about tinuran:sinabi winika:sinabi".split())
# left out on purpose, English has them too: to, may, at, o
# no swearing at all: the voice may be a real person's
SWEAR=re.compile(r"\b(put[a@*]+(ng)?|tang[ -]?ina\w*|'?t[a@]ngina\w*|punyeta|gag[oa]|gagu|tarantado\w*|ulol|leche\w*|pakshet|peste\w*|bwisit|kupal|hayop ka|lintik\w*|f+[u*]+c?k\w*|sh[i*]+t\w*|bullshit|damn\w*|hell|ass|asshole|bitch\w*|bastard\w*|wtf)\b",re.I)
GLUE=set("ang ng mga na sa si ni kay yung 'yung ung ko mo niya siya sya ako ikaw ka kayo sila kami tayo natin namin nila ito eto yan 'yan iyan yun 'yun 'to dito diyan dyan doon hindi di 'di wala walang meron pa ba eh e naman lang din rin daw raw kasi pero kung para parang ano anong bakit sino saan paano grabe talaga nga pala sana kaya tapos huwag wag ayaw gusto ay po opo oo oy uy hoy teka kuya pwede dapat isang lahat ganyan ganito mas pag kapag nang".split())
rows=[];sec=None;md=[f"# Script: {N}\n"]
for l in open(f'scripts/{N}.txt'):
    l=l.rstrip('\n')
    if l.startswith('#') or not l: continue
    if l.startswith('=='):
        sec,src,st=[x.strip() for x in l[2:].split('|')]
        md.append(f"\n## {sec}\n*Clip: {src}. Stamp: {st}*\n\n| | Steve says | Steve does |\n|---|---|---|"); continue
    i,t,a=[x.strip() for x in l.split('|')]
    assert sec,'a line comes before the first == section'
    rows.append((i,t)); md.append(f"| {i} | {t} | {a} |")
if not rows: sys.exit('FAIL: no lines in the script')
if len({r[0] for r in rows})!=len(rows): sys.exit('FAIL: duplicate id')
os.makedirs('docs/scripts',exist_ok=True); open(f'docs/scripts/{N}.md','w').write('\n'.join(md)+'\n')
words=lambda t:re.findall(r"'?[a-zñ]+(?:[-'][a-zñ]+)*",re.sub(r'\[.*?\]','',t).lower())
w=sum(len(words(t)) for _,t in rows)
print(f"{len(rows)} lines, {w} words, {sum(len(t) for _,t in rows)} voice characters, about {w/1.91/60:.1f} min of talking")
bad=[f'{i}: "{x}" is too formal, say "{DEEP[x]}"' for i,t in rows for x in words(t) if x in DEEP]
bad+=[f'{i}: "{m[0]}" is swearing' for i,t in rows for m in [SWEAR.search(re.sub(r'\[.*?\]','',t))] if m]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import voice_text   # numbers are said in English, "twenty four hours"
voiced=voice_text.write(N); print(f"voice text for ElevenLabs: docs/scripts/{N}.voice.txt, {sum(len(t) for _,t in voiced)} characters, changed: {' '.join(i for (i,a),(_,b) in zip(rows,voiced) if a!=b) or 'none'}")
cast={n.strip() for f in __import__('glob').glob('docs/pbb/names-*.txt') for n in open(f).read().split(',')}-{'Kuya','Big Brother','Ligtask'}
bad+=[f"{i}: nobody checked how {n} is said, listen to the show and add it to docs/pbb/say-SEASON.txt" for i,t in rows for n in sorted(cast) if re.search(rf"\b{n}\b",t) and n not in voice_text.NAMES]
bad+=[f'{i}: the voice would misread {" ".join(x)}, write it in words or add a rule to tools/voice_text.py' for i,t in voiced for x in [voice_text.problems(t)] if x]
if True:   # know the show first: every part of the brief is filled before a script passes
    b=f'episodes/{N}/brief.md'; heads=re.findall(r'(?m)^## (.+)$',open('docs/pbb/BRIEF.md').read())
    have=dict(re.findall(r'(?ms)^## ([^\n]+)\n(.*?)(?=^## |\Z)',re.sub(r'(?s)<!--.*?-->','',open(b).read()))) if os.path.exists(b) else {}
    empty=[h for h in heads if not have.get(h,'').strip()]
    if empty: bad.append(f"{b} is "+("missing: copy docs/pbb/BRIEF.md" if not have else "not filled in: "+', '.join(empty)))
STRESS=dict(p.split('=') for p in "kaya=KA-ya:can,ka-YA:that's_why basa=BA-sa:read,ba-SA:wet baba=BA-ba:chin,ba-BA:go_down tayo=TA-yo:us,ta-YO:stand bukas=BU-kas:tomorrow,bu-KAS:open puno=PU-no:tree,pu-NO:full upo=U-po:gourd,u-PO:sit aso=A-so:dog,a-SO:smoke gabi=ga-BI:night,GA-bi:taro hapon=HA-pon:afternoon,ha-PON:Japanese bago=BA-go:before,ba-GO:new sala=SA-la:living_room,sa-LA:sin tulog=TU-log:sleep,tu-LOG:asleep binaba=bi-na-BA:lowered,bi-NA-ba:wrong buhay=BU-hay:life,bu-HAY:alive saya=sa-YA:joy,SA-ya:skirt pala=pa-LA:so_it_was,PA-la:shovel".split())
for i,t in rows:
    for x in words(t):
        if x in STRESS: print(f'STRESS {i}: "{x}" is either {STRESS[x].replace(",", " or ").replace("_", " ")}. Pick one, then check it on the take'+(' (for "can", write káya in the voice text: it puts the stress on KA)' if x=='kaya' else ''))
long=[(i,t) for i,t in rows if len(words(t))>=4]; eng=[i for i,t in long if not GLUE & set(words(t))]
if long and len(eng)>len(long)/3: bad.append(f"{len(eng)} of {len(long)} longer lines have no Tagalog: {' '.join(eng)}")
elif eng: print('English only (fine if few):',' '.join(eng))
print('\n'.join('FAIL: '+b for b in bad) or 'PASS (whether it sounds natural and funny still needs a reader)')
sys.exit(bool(bad))
