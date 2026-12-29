exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('front/preprocess.cpp','''    void end_sharing() {
''','''    void end_sharing() {
        if (hold_program_files) return;  // a compile server reads C++ files again after the C files
''')
