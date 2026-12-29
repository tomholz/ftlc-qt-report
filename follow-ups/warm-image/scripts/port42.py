exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='arch/x64/codegen.cpp'
sub(f,"""        UnorderedMap<u64, u32> twins;
""","""        stamp("   write: hashed");
        UnorderedMap<u64, u32> twins;
""")
sub(f,"""        usize from = a.pos();
        a.code.resize(pos);
""","""        stamp("   write: places given");
        usize from = a.pos();
        a.code.resize(pos);
        stamp("   write: room for code");
""")
sub(f,"""        link.relocs.resize(relocs);
        each(""","""        link.relocs.resize(relocs);
        stamp("   write: room for references");
        each(""")
sub(f,"""    const bool at_once = kept.on &&""","""    if (kept.on) stamp("   write: room reserved");
    const bool at_once = kept.on &&""")
