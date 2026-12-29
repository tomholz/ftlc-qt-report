exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('front/libimage.cpp','''    if (hold_program_files && !only_seen)
        for (u32 s = 0; s < f.nsym; ++s)
            if (f.head[s] && (f.is_demand.empty() || !f.is_demand[s])) flt.want(s);
''','''    if (hold_program_files && !only_seen) {
        Vec<u8> on_demand(f.nsym, 0);
        for (u32 k : f.demand) on_demand[k] = 1;
        for (u32 s = 0; s < f.nsym; ++s)
            if (!on_demand[s] && each_record(f, s, [](u32, u32) { return true; })) flt.want(s);
    }
''')
sub('driver/main.cpp','include_offsets(look.text)','scan_text(look.text).includes')
