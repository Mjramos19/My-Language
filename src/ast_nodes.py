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


#stores a condition and its two possible branches
class IfStmt:
    def __init__(self, condition, then_branch, else_branch):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch


#stores a loop condition and body
class WhileStmt:
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


#reuses Binary to store logical expressions
class Logical(Binary):
    pass


#represents a break statement
class BreakStmt:
    pass

#stores a function name, parameters, and body
class FunctionStmt:
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body


#stores the function being called and its arguments
class Call:
    def __init__(self, callee, arguments):
        self.callee = callee
        self.arguments = arguments


#stores the value returned from a function
class ReturnStmt:
    def __init__(self, value):
        self.value = value
