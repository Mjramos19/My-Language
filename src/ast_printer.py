from ast_nodes import *

#prints AST's
class ASTPrinter:

    #method checks which type of expression it was given and formats accordingly
    #Calls itself recursively
    def print(self, exp):
        #literal(5) - 5
        if isinstance(exp, Literal):
            #formatting output
            #-----------------------------
            if isinstance(exp.value, bool):
                return str(exp.value).lower()

            if isinstance(exp.value, str):
                return f'"{exp.value}"'
            #-----------------------------
            return str(exp.value)

        #Unary("-", literal(5)) - (- 5)
        elif isinstance(exp, Unary):
            return f"({exp.operator} {self.print(exp.right)})"

        #Binary(literal(5), "+", literal(3)) - (+ 5 3)
        elif isinstance(exp, Binary):
            return f"({exp.operator} {self.print(exp.left)} {self.print(exp.right)})"

        #Grouping(literal(5)) - (group 5)
        elif isinstance(exp, Grouping):
            return f"(group {self.print(exp.expression)})"

        #Variable
        elif isinstance(exp, Variable):
            return exp.name.lexeme

        #Assign
        elif isinstance(exp, Assign):
            return f"(= {exp.name.lexeme} {self.print(exp.value)})"

        #format if statements
        elif isinstance(exp, IfStmt):
            result = f"(if {self.print(exp.condition)} {self.print(exp.then_branch)}"

            if exp.else_branch is not None:
                result += f" {self.print(exp.else_branch)}"

            return result + ")"

        #format while statements
        elif isinstance(exp, WhileStmt):
            return f"(while {self.print(exp.condition)} {self.print(exp.body)})"

        #format break statements
        elif isinstance(exp, BreakStmt):
            return "(break)"

        #format blocks
        elif isinstance(exp, BlockStmt):
            return "(block " + " ".join(self.print(s) for s in exp.statements) + ")"

        #format print statements
        elif isinstance(exp, PrintStmt):
            return f"(print {self.print(exp.expression)})"

        #format expression statements
        elif isinstance(exp, ExpressionStmt):
            return self.print(exp.expression)

        #format variable declarations
        elif isinstance(exp, VarStmt):
            return f"(var {exp.name.lexeme} {self.print(exp.initializer)})"