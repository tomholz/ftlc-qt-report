exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='ir/register_args.cpp'
sub(f,'''    if (!any) return;
    for_each_function(m, m.funcs, [&](Function& f) {
        Ty wty[4];''','''    if (!any && !kept.on) return;  // a kept function may return in registers, though none made for this program does
    for_each_function(m, m.funcs, [&](Function& f) {
        Ty wty[4];''')
s=open(f).read(); i=s.index('#include "'); open(f,'w').write(s[:i]+'#include "ir/kept.h"\n'+s[i:])
