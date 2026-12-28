# owners_app.py <dump with BODY lines> : body analysis time by owner, decided by the function's name and signature (the dump has no file names)
import re,sys,collections
t=collections.Counter(); n=collections.Counter(); un=collections.Counter(); mention=collections.Counter(); top=collections.defaultdict(collections.Counter); cnt=0
BUNDLED=('OT','hb_','AAT','CFF','graph','_hb','ossl','OSSL','SSL','ssl_','sk_','lh_','X509','EVP','sqlite3','png_','FT_','ft_','tt_','cff_','ASN1','BIO','i2d','d2i','d2v','i2r','pcre2','_pcre2','CRYPTO','EC_','RSA','jinit','jpeg','TT_','T1_','deflate','inflate','libinput','fma')
def own(sig):
    d=0;name=''
    for ch in sig:
        if ch=='<': d+=1
        elif ch=='>': d-=1
        elif ch=='(' and d<=0:
            if name.strip()=='' : name+=ch; continue   # "(anonymousN)::..."
            if name.strip().endswith('operator'): name+=ch; continue
            break
        elif d<=0: name+=ch
    return re.sub(r'\(?anonymous\d+\)::','',name).strip().split(' ')[-1]
for l in open(sys.argv[1],errors='replace'):
    m=re.match(r'BODY (\d) (.+?) ([\d.]+) ms constexpr (\d) (.*?) <- (-?\d+) (.*)$',l)
    if not m: continue
    cnt+=1; used,k,ms,_,sig,q,by=m.groups(); ms=float(ms); nm=own(sig); first=nm.split('::')[0]
    qt=lambda s: re.match(r'(Q[A-Z]|q[A-Z]|qt_|Qt|QT|qxp|HPack|qbswap|q\d)',s)
    if first=='glz': o='glaze (JSON library)'
    elif k=='runtime' or first.startswith('__ftl') or first in('std','chrono','ranges','filesystem'): o='C++ standard library (ftlc\'s own)'
    elif qt(first): o='Qt'
    elif first.startswith('operator') and re.search(r'\bQ[A-Z]\w+|\bQt',sig): o='Qt'
    elif first.startswith(BUNDLED): o='C/C++ libraries (HarfBuzz, OpenSSL, SQLite, ...), recognised by prefix'
    else: o='rest: application, other libraries, names not recognised'
    t[o]+=ms; n[o]+=1
    if used=='0': un[o]+=ms
    if 'glz' in sig or 'glz' in by: mention['mention glaze anywhere in signature or requester']+=ms
    top[o][re.sub(r'<.*','',nm)]+=ms
T=sum(t.values()); print('%d bodies, %.1f s'%(cnt,T/1000))
for o,v in t.most_common(): print('%6.2f s %5.1f%%  %7d bodies, of which unused %5.2f s  %s'%(v/1000,100*v/T,n[o],un[o]/1000,o))
for a,v in mention.items(): print('%6.2f s  %s'%(v/1000,a))
for o in ('glaze (JSON library)','Qt'):
    print('top',o,', '.join('%s %.2f s'%(a,v/1000) for a,v in top[o].most_common(12)))
