exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('front/parser.cpp','''                if (x.depth == 0 && x.ns == n.e.ns && x.kind == EntryKind::Func && static_cast<Func*>(x.p)->own_entry)
                    return append(&x.p);''','''                if (x.depth == 0 && x.ns == n.e.ns && x.kind == EntryKind::Func && static_cast<Func*>(x.p)->own_entry
                    && (!parse_setup.serve || x.seq == n.e.seq))  // each reading of the header made its own copies
                    return append(&x.p);''')
