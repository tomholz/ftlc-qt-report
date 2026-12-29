import re,sys,time,subprocess
for _ in range(300):
    a=int(re.search(r'MemAvailable:\s+(\d+)',open('/proc/meminfo').read())[1])>>10
    busy=subprocess.run("ps -eo comm,pcpu --no-headers | grep -cE '^(ftlc|cc1|perf|ld)'",shell=True,capture_output=True,text=True).stdout.strip()
    if a>=int(sys.argv[1]) and busy=='0' and float(open('/proc/loadavg').read().split()[0])<4: print(f'available {a} MB, load ok'); sys.exit(0)
    time.sleep(2)
sys.exit(f'not idle: available {a} MB, compilers {busy}')
