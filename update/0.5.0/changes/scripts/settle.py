# settle.py <file> <choice>...: settles each conflict left by step.sh, in order: a = 0.5.0's side, b = ours, or a python expression in a and b giving the text
import re,sys
C=re.compile(r'<<<<<<< 0\.5\.0\n(.*?)\|\|\|\|\|\|\| before\n(.*?)=======\n(.*?)>>>>>>> change\n',re.S)
f,*L=sys.argv[1:]; s=open(f).read(); assert len(C.findall(s))==len(L),(f,len(C.findall(s)),len(L)); it=iter(L)
open(f,'w').write(C.sub(lambda m: eval(next(it),{'a':m[1],'b':m[3],'o':m[2]}),s))
