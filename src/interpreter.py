from ast_nodes import *

#signals the nearest loop to stop
class BreakSignal(Exception):
    pass


#carries a return value out of the current function
class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class Environment:
    def __init__(self, parent = None):
        self.values = {}
        self.parent = parent


    #finds the closest scope that contains this name
    def find(self, name):
        scope = self
        while scope is not None:
            if name.lexeme in scope.values:
                return scope
            scope = scope.parent

        raise RuntimeError(f"Undefined variable '{name.lexeme}' on line {name.line}")

    
#stores a declared function and the scope where it was defined
class ChudFunction:
    def __init__(self, declaration, closure):
        self.declaration = declaration
        self.closure = closure

    def call(self, interpreter, arguments):
        params = self.declaration.params
        if len(arguments) != len(params):
            raise RuntimeError(f"Expected {len(params)} arguments but got {len(arguments)}")

        previous = interpreter.environment
        interpreter.environment = Environment(self.closure)
        for param, value in zip(params, arguments):
            interpreter.environment.values[param.lexeme] = value

        try:
            interpreter.interpret(self.declaration.body.statements)
        except ReturnSignal as signal:
            return signal.value
        finally:
            interpreter.environment = previous

        return None


#built-in type check (CHUD stores all numbers as floats)
def is_number(*arguments):
    if len(arguments) != 1:
        raise RuntimeError("isNumber expects one argument")
    return type(arguments[0]) in (int, float)


class Interpreter:

    def __init__(self):
        self.environment = Environment()
        self.environment.values["isNumber"] = is_number

    #determines what type of expression we are evaluating
    def evaluate(self, expr):

        #literal values can be returned directly
        if isinstance(expr, Literal):
            return expr.value

        #read or update the closest variable with this name
        elif isinstance(expr, Variable):
            scope = self.environment.find(expr.name)
            return scope.values[expr.name.lexeme]

        elif isinstance(expr, Assign):
            scope = self.environment.find(expr.name)
            value = self.evaluate(expr.value)
            scope.values[expr.name.lexeme] = value
            return value

        #evaluate arguments and call the function
        elif isinstance(expr, Call):
            callee = self.evaluate(expr.callee)
            arguments = [self.evaluate(arg) for arg in expr.arguments]

            if isinstance(callee, ChudFunction):
                return callee.call(self, arguments)
            if callee is is_number:
                return is_number(*arguments)

            raise RuntimeError("Can only call functions")

        #eval the expression inside parentheses
        elif isinstance(expr, Grouping):
            return self.evaluate(expr.expression)

        #eval unary expressions
        elif isinstance(expr, Unary):
            right = self.evaluate(expr.right)

            if expr.operator == "-":
                return -right
            elif expr.operator == "!":
                return not self.is_truthy(right)
            
        #only evaluate the right side when needed
        elif isinstance(expr, Logical):
            left = self.evaluate(expr.left)

            if expr.operator == "or" and self.is_truthy(left):
                return left

            if expr.operator == "and" and not self.is_truthy(left):
                return left

            return self.evaluate(expr.right)
        
        #eval binary expressions
        elif isinstance(expr, Binary):
            left = self.evaluate(expr.left)
            right = self.evaluate(expr.right)

            if expr.operator == "+":
                return left + right

            elif expr.operator == "-":
                return left - right

            elif expr.operator == "*":
                return left * right

            elif expr.operator == "/":
                return left / right

            elif expr.operator == "%":
                return left % right

            elif expr.operator == ">":
                return left > right

            elif expr.operator == ">=":
                return left >= right

            elif expr.operator == "<":
                return left < right

            elif expr.operator == "<=":
                return left <= right

            elif expr.operator == "==":
                return left == right

            elif expr.operator == "!=":
                return left != right

        raise RuntimeError("Unknown expression")


    #determines whether a value is true or false
    def is_truthy(self, value):
        if value is None:
            return False

        if isinstance(value, bool):
            return value

        return True

    
    #calls execute function on a list of statements
    def interpret(self, statements):
        for statement in statements:
            self.execute(statement)


    #executes an individual statement
    def execute(self, statement):

        #expression statement
        if isinstance(statement, ExpressionStmt):
            self.evaluate(statement.expression)

        #print statement
        elif isinstance(statement, PrintStmt):
            value = self.evaluate(statement.expression)
            print(self.stringify(value))

        #var statement
        elif isinstance(statement, VarStmt):
            name = statement.name
            if name.lexeme in self.environment.values:
                raise RuntimeError(f"Variable '{name.lexeme}' already declared in this scope on line {name.line}")

            self.environment.values[name.lexeme] = self.evaluate(statement.initializer)

        #store the function in the current scope
        elif isinstance(statement, FunctionStmt):
            name = statement.name
            if name.lexeme in self.environment.values:
                raise RuntimeError(f"Name '{name.lexeme}' already declared in this scope on line {name.line}")

            self.environment.values[name.lexeme] = ChudFunction(statement, self.environment)

        #exit the function with its return value
        elif isinstance(statement, ReturnStmt):
            raise ReturnSignal(self.evaluate(statement.value))

        #---start of AI code---
        #used AI to help debug this portion of code
        #execute the correct branch based on the condition
        elif isinstance(statement, IfStmt):
            if self.is_truthy(self.evaluate(statement.condition)):
                self.execute(statement.then_branch)
            elif statement.else_branch is not None:
                self.execute(statement.else_branch)

        #repeat until the condition is false or break is reached
        elif isinstance(statement, WhileStmt):
            try:
                while self.is_truthy(self.evaluate(statement.condition)):
                    self.execute(statement.body)
            except BreakSignal:
                pass

        #signal the nearest loop to stop
        elif isinstance(statement, BreakStmt):
            raise BreakSignal()
        #---end of AI code---
        
        #block statement
        elif isinstance(statement, BlockStmt):
            #give the block its own scope and restore the old one on exit
            previous = self.environment
            self.environment = Environment(previous)
            try:
                self.interpret(statement.statements)
            finally:
                self.environment = previous


    #converts values to readable output
    def stringify(self, value):

        if value is None:
            return "nil"

        if isinstance(value, bool):
            return str(value).lower()

        if isinstance(value, float) and value.is_integer():
            return str(int(value))

        return str(value)
