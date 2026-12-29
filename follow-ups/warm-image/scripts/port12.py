exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('driver/main.cpp','''        std::fprintf(stderr, "MEM %s %ld MB, at %.2f s\\n", what, b / 256, Ftl::since_fork());
''','''        long own = 0;
        static const bool detail = std::getenv("FTLC_MEMLOG")[0] == '2';
        if (detail)
            if (FILE* f = std::fopen("/proc/self/smaps_rollup", "r")) {
                char line[256];
                while (std::fgets(line, sizeof line, f)) std::sscanf(line, "Private_Dirty: %ld", &own);
                std::fclose(f);
            }
        std::fprintf(stderr, "MEM %s %ld MB, at %.2f s; own pages %ld MB\\n", what, b / 256, Ftl::since_fork(), own / 1024);
''')
