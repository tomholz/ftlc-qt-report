exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='ir/pipeline.cpp'
sub(f,'''    if (kept.on && sink) sink->join_kept(m);
''','''    if (kept.on && sink) sink->join_kept(m);
    if (kept.on) stamp("  kept code joined");
''')
sub(f,'''        phase(f);
    }, false);
''','''        u64 t0 = kept.on ? loop_clock() : 0;
        usize insts = 0;
        if (t0) for (Block* b : f.blocks) insts += b->insts.size();
        phase(f);
        if (t0 && loop_clock() - t0 > 50'000'000)
            std::fprintf(stderr, "AT    slow: %s %.3f s, %zu instructions\\n", f.name.c_str(), f64(loop_clock() - t0) / 1e9, insts);
    }, false);
''')
f='arch/x64/codegen.cpp'
sub(f,'''    if (img.link.pie) emit_relocate(img);
    img.link.code =''','''    if (kept.on) stamp("  write: code in one piece");
    if (img.link.pie) emit_relocate(img);
    img.link.code =''')
f='os/linux/elf.cpp'
s=open(f).read()
a='''    const u8 pad[16] = {};
    auto bytes = [](const void* p, usize n)'''
assert s.count(a)==1
s=s.replace(a,'''    stamp("  write: addresses filled in");
'''+a)
a='''    Vec<u64> str_addr(m.strings.size(), 0), glob_addr(m.globals.size(), 0);
'''
assert s.count(a)==1
s=s.replace(a,'''    stamp("  write: live data found");
'''+a)
a='''    const bool syms = img.debug'''
assert s.count(a)==1
s=s.replace(a,'''    stamp("  write: data laid out");
'''+a)
open(f,'w').write(s)
