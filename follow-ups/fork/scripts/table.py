# table.py <prefix>: one line per run in raw/<prefix>*.json
import json,glob,sys,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in sorted(glob.glob(f'{H}/raw/{sys.argv[1]}*.json')):
    o=json.load(open(p))
    if 'res' not in o: continue
    k=o['oom'][o['oom'].index('oom_kill')+1]
    print(f"{o['name']:20} procs {o['procs']:4} at once {o['P']:2} wall {o['wall']:6.1f}  front end done {o['frontend_done']:6.1f}  cpu {o['cpu']:6.0f}  peak {o['peak_sum_GiB']:5.2f} GiB  largest {o['max_rss_GiB']:5.2f}  longest {o['longest']:5.1f}  failed {o['fail']} oom {k} written {o.get('written_MB',0):6.0f} MB  sum fe {o['sum_frontend_wall']:.0f} be {o['sum_after_frontend_wall']:.0f}")
