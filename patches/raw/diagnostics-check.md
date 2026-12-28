| error \ in a | free function | static function | inline function | member defined outside its class | member defined inside its class | function template |
|---|---|---|---|---|---|---|
| unbalanced ( | yes / yes / yes | yes / yes / yes | yes / yes / yes | yes / yes / yes | yes / no / no | yes / no / no |
| missing ; | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | yes / no / no |
| undeclared name | yes / yes / yes | yes / yes / yes | yes / yes / yes | yes / yes / yes | yes / no / no | yes / yes / yes |
| unknown type | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | yes / no / no |
| too few arguments | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | no / no / no |
| no such member | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | yes / no / no |
| private member | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | no / no / no |
| assignment to const | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | no / no / no |
| int = string | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | no / no / no |
| static_assert(false) | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | no / no / no |
| duplicate local | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | yes / no / no |
| goto without label | yes / yes / no | yes / yes / no | yes / yes / no | yes / yes / no | yes / no / no | no / no / no |
Each cell: reported by g++ / by ftlc / by ftlc with delayed bodies and the token check (FTLC_LAZYALL=3 FTLC_LAZYCHECK=1). {'g++': 66, 'ftlc': 49, 'delayed': 9} of 72
