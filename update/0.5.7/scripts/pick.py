#!/usr/bin/env python3
# pick.py <out tree> [keep-name ...]: work/six (0.5.7 + the new fixes) plus the merged 0.5.6 baseline (work/mb2) without the
# parts that 0.5.7 replaced with its own per-file code. A dropped hunk is named by a text in its added (or removed) lines.
# Names given as arguments are kept after all (to test one family at a time).
import re,subprocess,os,shutil,sys
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/work/'; out=sys.argv[1]; keep_fam=set(sys.argv[2:])
DROP={
 'reads_partial':['reads_partial'],
 'inst_view':['An instantiation whose text is in this file'],
 'issue119':['static Func* entry_funcs(const Entry& e)','auto borrowed = [&](const Func* f)','if (tail != &kept) *tail = f;','Func* head = entry_funcs(st[i]);','if (!gone) unit_hidden_funcs_[sym].push_back(f);'],
 'later_units_copy':['later_units_copy'],
 'seen_before_hidden':['Before fn_name_hidden, which notes a function as seen in this file'],
 'forget_on_redecl':['if (fn_views_) forget_lookup(sym);'],
 'issue116':['const bool file_static = decl_internal_ && in_tu_main(loc);','if (tu_main_lines_) note_fn_view(f, name, loc);','static_cast<Func*>(e->p)->own_entry) f->own_entry = true;','f->own_entry |= file_static','any_of(cands, [](Func* c) { return c->own_entry; })'],
}
d=subprocess.run(['diff','-ru','six/src','mb2/src'],cwd=W,capture_output=True,text=True).stdout
res=[];used={t:0 for v in DROP.values() for t in v}; fam={t:k for k,v in DROP.items() for t in v}; n=dropped=0
for part in re.split(r'(?m)^diff -ru .*\n',d)[1:]:
    head,*hs=re.split(r'(?m)^(?=@@ )',part); keep=[]
    for h in hs:
        n+=1; body='\n'.join(l for l in h.split('\n')[1:] if l[:1] in '+-')
        hit=[t for t in used if t in body]
        for t in hit: used[t]+=1
        if hit and not all(fam[t] in keep_fam for t in hit): dropped+=1; continue
        keep.append(h)
    if keep: res.append(re.sub(r'(?m)^(---|\+\+\+) (?:six|mb2)/(\S+).*',r'\1 x/\2',head)+''.join(keep))
miss={t for t,k in used.items() if not k}
print(f'{n} hunks, {dropped} dropped;', 'texts not found: '+repr(miss) if miss else 'every text found')
shutil.rmtree(out,ignore_errors=True); os.makedirs(out); shutil.copytree(W+'six/src',out+'/src')
r=subprocess.run(['patch','-p1','--no-backup-if-mismatch'],input=''.join(res),cwd=out,capture_output=True,text=True)
bad=[l for l in r.stdout.split('\n') if 'FAILED' in l or 'fuzz' in l or 'reject' in l]; print('patch:', bad or 'clean')
