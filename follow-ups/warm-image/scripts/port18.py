exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/parser.cpp'
sub(f,'''        reopen_group();
        if (lazy_all_) settle_bodies();
''','''        reopen_group();
        // What the end of every program asks for
        rt(HookId::rt_exit);
        if (stack_protector)
            for (const char* f : {"__ftl_ssp_init", "__stack_chk_fail"}) rt(f);
        if (lazy_all_) settle_bodies();
''')
