#Lab 5 — Variables

##Setup and run

Run this command from the repository root:
'''
python src/chud.py test/lab5/variables.chud
```

Replace `variables.chud` with the filename of the example you want to run.

##Design choices

- A name has to be declared before it can be read or assigned.
- A variable with no starting value is `nil`.
- Declaring a name twice in the same scope gives an error. An inner block can declare its own variable with that name.

##Declaration, access, and assignment

###variables.chud

```
var count = 2;
print count;
count = count + 3;
print count;

var empty;
print empty;

{
  count = count + 1;
}
print count;
```

Output

```
2
5
nil
6
```

`count` starts at 2, changes to 5, and goes up to 6 inside the block. `empty` prints `nil`.

##Textbook scope example

###scope.chud

```
var a = "global a";
var b = "global b";
var c = "global c";
{
  var a = "outer a";
  var b = "outer b";
  {
    var a = "inner a";
    print a;
    print b;
    print c;
  }
  print a;
  print b;
  print c;
}
print a;
print b;
print c;
```

Output

```
inner a
outer b
global c
outer a
outer b
global c
global a
global b
global c
```

Each print uses the closest declaration. The inner block finds its own `a`, the outer block’s `b`, and the global `c`. When each block ends, its variables go out of scope.

##Error examples

Run each example separately. Line numbers match the test files.

###missing_brace.chud

```
{
  print 1;
```

Output

```
Syntax Error: Expected '}' to close block opened on line 2
```

###extra_brace.chud

```
}
```

Output

```
Syntax Error: Unmatched '}' on line 2
```

###invalid_target.chud

```
(a) = 2;
```

Output

```
Syntax Error: Invalid assignment target on line 2
```

###before_declaration.chud

```
print score;
var score = 1;
```

Output

```
Runtime Error: Undefined variable 'score' on line 2
```

###undefined_assignment.chud

```
score = 1;
```

Output

```
Runtime Error: Undefined variable 'score' on line 2
```

###out_of_scope.chud

```
{ var local = 1; }
print local;
```

Output

```
Runtime Error: Undefined variable 'local' on line 3
```

###redeclaration.chud

```
var score = 1;
var score = 2;
```

Output

```
Runtime Error: Variable 'score' already declared in this scope on line 3
```

###missing_name.chud

```
var = 1;
```

Output

```
Syntax Error: Expected variable name on line 2
```

###missing_semicolon.chud

```
var score = 1
```

Output

```
Syntax Error: Expected ';' after variable declaration on line 4
```

###missing_value.chud

```
var score = ;
```

Output

```
Syntax Error: Unexpected token ';' on line 2
```
