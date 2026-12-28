# bench.py <runs> <label>=<cmd> ... : best wall time and peak MB of each command, in the current directory, no output kept
import subprocess,sys,os,resource,time
for a in sys.argv[2:]:
    l,c=a.split("=",1); r=[]
    for _ in range(int(sys.argv[1])):
        p=subprocess.run(["/usr/bin/time","-f","T %e %M","timeout","300","sh","-c",c],capture_output=True,text=True)
        t=[x for x in p.stderr.splitlines() if x.startswith("T ")][-1].split()
        r.append((float(t[1]),int(t[2])//1024,p.returncode))
        err=[x for x in p.stderr.splitlines() if "error" in x][:1]
    print(f"{l:28s} best {min(r)[0]:6.2f} s  worst {max(r)[0]:6.2f} s  {min(x[1] for x in r)}-{max(x[1] for x in r)} MB  rc {r[-1][2]} {err}",flush=True)
