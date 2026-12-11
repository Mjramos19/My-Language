# Lab 6 - Control Flow

Run from the repository root with Python: `python src/chud.py test/lab6/if_while.chud`
replace the test filename to run other test files

## if and while

Variable declarations need braces in a control statement body. An else matches the nearest unmatched if.

if_while.chud:

if (true) print "yes"; else print "no";
var i = 0;
while (i < 3) { print i; i = i + 1; }

Output:
yes
0
1
2

declaration_error.chud:

if (true) var x = 1;

Output:
Syntax Error: Variable declaration requires braces on line 1

declaration_valid.chud:

if (true) { var x = 1; print x; }

Output:
1

dangling_else.chud:

if (true) if (false) print "wrong"; else print "inner";

Output:
inner

if_error.chud:

if true) print 1;

Output:

Syntax Error: Expected '(' after if on line 1


while_error.chud:

while (false print 1;

Output:
Syntax Error: Expected ')' after while condition on line 1


## for loops

Desugaring converts a for loop into existing while and block nodes. The initializer runs once, the condition controls the loop, and the increment runs after each iteration.


for.chud:

for (var i = 0; i < 3; i = i + 1) print i;
var j = 0;
for (; j < 2;) { print j; j = j + 1; }

Output:
0
1
2
0
1


for_error.chud:

for (var i = 0; i < 3; i = i + 1 { print i; }

Output:

Syntax Error: Expected ')' after for clauses on line 1


for_open_error.chud:

for var i = 0; i < 3; i = i + 1) print i;

Output:
Syntax Error: Expected '(' after for on line 1
Syntax Error: Expected ';' after expression on line 1


## logical operators

AND has higher precedence than OR. Both skip the right operand when the left determines the result.

logical.chud:

print true or false and false;
print false and missing;
print true or missing;

Output:
true
false
true


## extra credit: break

Break exits the nearest loop. The parser does not accept break outside loops.

break.chud:

for (var i = 0; i < 3; i = i + 1) { while (true) { if (true) break; } print i; }
while (true) { if (true) { break; } }
for (;;) { break; }
print "done";

Output:
0
1
2
done


break_error.chud:

break;

Output:
Syntax Error: Break outside loop on line 1