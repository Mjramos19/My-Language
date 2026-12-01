#All AST node classes

#stores a literal value
class Literal:
    def __init__(self, value):
        self.value = value

#stores an operator and an expression
class Unary:
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right

#stores an operator and two expressions
class Binary:
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

#stores an expression grouped inside parentheses
class Grouping:
    def __init__(self, expression):
        self.expression = expression

#stores an expression statement
class ExpressionStmt:
    def __init__(self, expression):
        self.expression = expression


#stores a print statement
class PrintStmt:
    def __init__(self, expression):
        self.expression = expression

#stores the name of a variable being read
class Variable:
    def __init__(self, name):
        self.name = name


#stores a variable name and its new value expression
class Assign:
    def __init__(self, name, value):
        self.name = name
        self.value = value


#stores a variable declaration and its initializer
class VarStmt:
    def __init__(self, name, initializer):
        self.name = name
        self.initializer = initializer


#stores the statements inside a block
class BlockStmt:
    def __init__(self, statements):
        self.statements = statements