# Which change regions of the correctness patch (numbered by hunks.py, on 0.4.28) belong to which issue.
# BASE: declarations and helpers that do nothing until another region calls them; present in every variant.
BASE=[25,28,29,30,31,32,34,35,36,37,39,40,54,56,57,113,116,121,126,129,50]
G={
 '138':  [7],                              # C struct member named `template`
 '121':  [8,117,118],                      # concepts named like std templates (#121, #147, #170 and unfiled BUGS row 85)
 '125a': [9],                              # first_arg_is_member_value: does not complete the class
 '125':  [24],                             # decltype(&C<T>::f) instantiates the body
 '188':  [10,16,17,18,19,33,90,93,99],     # using namespace std inside a namespace
 '213':  [11,12],                          # namespace alias on the last line of a header
 '185':  [13,14,15,20,21,45,46,47,89,125], # S({a, b}) parenthesized aggregate
 '211':  [23,48],                          # implicit virtual destructor compiled too early
 '202':  [27],                             # token stream capacity
 '122':  [127,128],                        # __PRETTY_FUNCTION__ member names
 '184':  [44,96,112,114],                  # pair of an incomplete type
 'initlist':[111],                         # initializer_list argument not completed early
 '214':  [38,98],                          # static overload, late body
 '203':  [53],                             # clean-up code inside requires
 '203b': [55,119,120],                     # free nodes of requires expressions
 '183':  [41,100,101,102,105],             # later using-directive
 '168':  [42],                             # function declared later in a re-read header
 '190':  [108,109,110,115],                # function template of another file
 '212':  [91,92],                          # recursive static overload
 '119':  [94],                             # using q::operator==
 '116':  [95],                             # static overload with a C file
 '116c': [106],                            # static operator with a C file
 '169':  [49,51,52],                       # empty base overwrites
 '151':  [97,107],                         # dead node per conversion check
 '186':  [103,104],                        # ref-qualified member behind a comma
 '152':  [58],                             # function needed by its address only (this region also fills func_id_used_)
 'mem':  [0,1,2,3,4,5,6,26,130,131,132,122,123], # measurement output, freeing the parser and the front-end arena
 'fp':   [22,43]+list(range(59,89))+[124], # function pointer dispatchers: #139 (memory), #216, member pointers
}
import sys
ALL=[g for g in G]
used=BASE+[x for v in G.values() for x in v]
assert sorted(used)==list(range(133)),(set(range(133))-set(used),[x for x in used if used.count(x)>1])
