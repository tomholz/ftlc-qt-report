# weights.py <result.json> <widgets|app>: wall time per file of a per-file run, used to balance groups and to start the longest first
import json,sys,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
json.dump({r['first']:round(r['wall'],3) for r in json.load(open(sys.argv[1]))['res']},open(f'{H}/raw/weights-{sys.argv[2]}.json','w'),indent=0)
