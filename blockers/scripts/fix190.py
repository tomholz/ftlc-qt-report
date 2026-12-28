# fix190.py <tree>: corrects our #190 part (function templates seen per file) in a 0.4.28 tree that has it
import sys
def ed(p,a,b):
    p=sys.argv[1]+'/src/'+p; s=open(p,encoding='latin1').read(); assert s.count(a)==1,(p,a,s.count(a)); open(p,'w',encoding='latin1').write(s.replace(a,b))
ed('front/lexer.h','    Vec<Vec<u32>> unit_exact_reads;\n','    Vec<Vec<u32>> unit_exact_reads;\n    Vec<u8> unit_reads_partial;\n')
ed('front/parser.h','    const Vec<Vec<u32>>* exact_reads = nullptr;\n','    const Vec<Vec<u32>>* exact_reads = nullptr;\n    const Vec<u8>* reads_partial = nullptr;\n')
ed('driver/main.cpp','            parse_setup.exact_reads = &plan.unit_exact_reads;\n','            parse_setup.exact_reads = &plan.unit_exact_reads;\n            parse_setup.reads_partial = &plan.unit_reads_partial;\n')
ed('front/preprocess.cpp','    UnorderedSet<u32> unit_files, unit_reads_all;\n','''    UnorderedSet<u32> unit_files, unit_reads_all;
    // Reads that began with their guard defined, so they hold no declarations, and that guard. A file that reuses one
    // without having the guard defined has an incomplete list of reads.
    UnorderedMap<u32, u32> empty_reads;
    bool reads_partial = false;
''')
ed('front/preprocess.cpp','        if (bg && is_defined(bg)) unit_read_of.try_emplace(id, n);\n','        if (bg && is_defined(bg)) empty_reads[n] = bg;\n        if (bg && is_defined(bg)) unit_read_of.try_emplace(id, n);\n')
ed('front/preprocess.cpp','            u32 m = take_back(work);\n            if (auto u = unit_read_of','            u32 m = take_back(work);\n            if (auto e = empty_reads.find(m); e != empty_reads.end() && !is_defined(e->second)) reads_partial = true;\n            if (auto u = unit_read_of')
ed('front/preprocess.cpp','        sort(x);\n        unit_reads_all.clear()','        sort(x);\n        program_files->unit_reads_partial.push_back(exchange(reads_partial, false));\n        unit_reads_all.clear()')
ed('front/sema_templates.cpp','&& unseen_exact(td)) return false;','&& unseen_exact(td)\n        && !(*parse_setup.reads_partial)[tu_count_]) return false;')
