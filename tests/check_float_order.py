# Run from the thesis root after a build (make check runs it). Source order of headings and floats vs their order in the PDF. Reports every float that lands after a later heading.
import re,glob,subprocess,sys
aux=''.join(open(f).read() for f in glob.glob('*.aux')+glob.glob('chapters/*.aux'))
num={m[1]:m[2] for m in re.finditer(r'\\newlabel\{([^}]+)\}\{\{([^}]*)\}',aux)}
files=['chapters/ch%d.tex'%i for i in range(1,7)]+['appendix_impl.tex']
exp=[]; ch=0; sec=sub=0; letters='AB'
for f in files:
    src=re.sub(r'(?<!\\)%.*','',open(f).read())
    for m in re.finditer(r'\\(chapter|section|subsection)\{|\\begin\{(figure|table|algorithm)\}(.*?)\\end\{\2\}',src,re.S):
        if m[1]=='chapter':
            ch+=1; sec=sub=0; continue
        if m[1]=='section': sec+=1; sub=0
        elif m[1]=='subsection': sub+=1
        c=str(ch) if ch<=6 else letters[ch-7]
        if m[1]: exp.append(('H',c+'.'+str(sec)+('.'+str(sub) if m[1]=='subsection' else '')))
        else:
            lab=re.search(r'\\label\{([^}]+)\}',m[3])
            exp.append((m[2][0].upper(),num.get(lab[1],'?') if lab else '?'))
# actual order in PDF
txt=subprocess.run(['pdftotext','-layout','main.pdf','-'],capture_output=True,text=True).stdout.split('\f')
act=[]; started=False
for p,page in enumerate(txt,1):
    for line in page.splitlines():
        if re.match(r'\s+CHAPTER 1\s*$',line): started=True
        if not started: continue
        h=re.match(r'^\s{0,14}((?:\d|[AB])\.\d+(?:\.\d+)?)\s{1,6}[A-Z][A-Za-z(]',line)
        if h: act.append(('H',h[1],p))
        c=re.match(r'^\s*(Figure|Table|Algorithm) ((?:\d|[AB])(?:\.\d+)?)(:| [A-Z])',line)
        if c and not re.match(r'^\s*\w+ [\dAB.]+ (and|lists|shows|gives|reports|summar)',line): act.append((c[1][0],c[2],p))
apos={(k,v):i for i,(k,v,p) in enumerate(act)}
apage={(k,v):p for k,v,p in act}
missing=[e for e in exp if e not in apos]
print('missing in PDF scan:',missing)
bad=0
for i,e in enumerate(exp):
    if e[0]=='H' or e not in apos: continue
    # next heading after the float in source
    nxt=next((x for x in exp[i+1:] if x[0]=='H' and x in apos),None)
    prev=next((x for x in reversed(exp[:i]) if x[0]=='H' and x in apos),None)
    if nxt and apos[e]>apos[nxt]:
        bad+=1; print(f"CROSSED  {e[0]} {e[1]:6} (pdf p{apage[e]}) belongs before heading {nxt[1]} (pdf p{apage[nxt]})")
    if prev and apos[e]<apos[prev]:
        bad+=1; print(f"EARLY    {e[0]} {e[1]:6} (pdf p{apage[e]}) appears before its heading {prev[1]} (pdf p{apage[prev]})")
print('floats checked:',sum(1 for e in exp if e[0]!='H' and e in apos),' order problems:',bad)
sys.exit(1 if bad or missing else 0)
