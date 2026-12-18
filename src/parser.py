from ast_nodes import *

class Parser:
    def __init__(self, tokens):
        #list of tokens
        self.tokens = tokens
        self.current = 0
        self.had_error = False
        self.loop_depth = 0 #tracks how many loops we are inside
        self.function_depth = 0

    #checks whether or not the current token is the end of file token
    def at_the_end(self):
        return self.peek_current().token_type == "EOF"


    #returns the current token without moving current positoion
    def peek_current(self):
        return self.tokens[self.current]


    #return the current token and move position up 1 in list of tokens
    def move_up(self):
        if not self.at_the_end():
            self.current += 1
        return self.tokens[self.current-1]


    #helper function to look for specific token type
    def check_for_token(self, token_type):
        if self.at_the_end():
            return False
        #True if current token matches specified type
        return self.peek_current().token_type == token_type


    #Looking for matching tokens and move up if found
    def find_match(self, *types):
        #loops through list of token type arguments passed in
        for t in types:
            #if match is found, capture it and move up
            if self.check_for_token(t):
                self.move_up()
                return True

        return False


    #main function for parsing statements and handles syntax errors
    def parse(self):
        statements = []

        while not self.at_the_end():
            try:
                statements.append(self.statement())
            except SyntaxError as e:
                self.had_error = True
                print(f"Syntax Error: {e}")
                self.synchronize()

        return statements


    def expression(self):
        return self.assignment()


    #assignment comes after the operators on either side
    def assignment(self):
        expr = self.logical_or()
        if not self.find_match("EQUAL"):
            return expr

        equals = self.tokens[self.current - 1]
        if not isinstance(expr, Variable):
            raise SyntaxError(f"Invalid assignment target on line {equals.line}")

        #parses the right side recursively
        return Assign(expr.name, self.assignment())


    #parses or expressions
    #lower precedence than and
    def logical_or(self):
        expr = self.logical_and()

        while self.find_match("OR"):
            expr = Logical(expr, "or", self.logical_and())

        return expr


    #parses and expressions
    #higher precedence than or
    def logical_and(self):
        expr = self.equality()

        while self.find_match("AND"):
            expr = Logical(expr, "and", self.equality())

        return expr

    
    #parses the equality expressions that use == or != 
    def equality(self):
        #parses left side
        expr = self.comparison()

        #checks if next token is == or !=
        while self.find_match("DOUBLE_EQUAL", "EXCLAMATION_EQUAL"):
            operator = self.tokens[self.current - 1].lexeme
            right = self.comparison()
            #make node with left side, operator, right side
            expr = Binary(expr, operator, right)

        return expr


    #Parses the comparison expressions
    def comparison(self):
        #addition and subtraction take precedence, so handle that first
        expr = self.term()

        #checks if next token is <, >, <=, or >=
        while self.find_match("LESS", "GREATER", "LESS_EQUAL", "GREATER_EQUAL"):
            operator = self.tokens[self.current - 1].lexeme
            right = self.term()
            #make node with left side, operator, right side
            expr = Binary(expr, operator, right)

        return expr


    #Parses additiopn and subtraction
    def term(self):
        #multiplication and division take precedence, so handle that first
        expr = self.factor()

        #checks if next token is + or -
        while self.find_match("PLUS", "MINUS"):
            operator = self.tokens[self.current - 1].lexeme
            right = self.factor()
            #make node with expr, operator, right side
            expr = Binary(expr, operator, right)

        return expr


    #parses multiplication and division
    def factor(self):
        #unary takes precedence, so handle that first
        expr = self.unary()

        #checks if next token is * or /
        while self.find_match("STAR", "SLASH", "PERCENT"):
            operator = self.tokens[self.current - 1].lexeme
            right = self.unary()
            #make node with expr, operator, right side
            expr = Binary(expr, operator, right)

        return expr


    #parses unary like - and !
    def unary(self):
        #checks if next token is - or !
        if self.find_match("MINUS", "EXCLAMATION"):
            operator = self.tokens[self.current-1].lexeme
            right = self.unary()
            #make unary node with operator and right side
            #has to call itself to handle multiple operatorss
            return Unary(operator, right)

        return self.call()


    #parses function calls after a variable or other expression
    def call(self):
        expr = self.primary()

        while self.find_match("LEFT_PAREN"):
            arguments = []
            if not self.check_for_token("RIGHT_PAREN"):
                arguments.append(self.expression())
                while self.find_match("COMMA"):
                    arguments.append(self.expression())

            self.require("RIGHT_PAREN", "Expected ')' after arguments")
            expr = Call(expr, arguments)

        return expr


    #parses numbers, strings, booleans, and grouped expressions
    #also the final level of the chain of parsing
    def primary(self):
        #if number or string literal, make literal node
        if self.find_match("NUMBER", "STRING"):
            return Literal(self.tokens[self.current-1].literal)

        #if identifier, read a variable
        if self.find_match("IDENTIFIER"):
            return Variable(self.tokens[self.current - 1])

        #if true, make literal true node
        if self.find_match("TRUE"):
            return Literal(True)

        #if false, make literal false node
        if self.find_match("FALSE"):
            return Literal(False)

        #if nil, make a literal with no value
        if self.find_match("NIL"):
            return Literal(None)

        #if we find a left parentheses, parse the expression and make a grouping node
        if self.find_match("LEFT_PAREN"):
            expr = self.expression()

            #if it does not find a closing parentheses in the expression, raise error
            if not self.find_match("RIGHT_PAREN"):
                raise SyntaxError(f"Expected ')' on line {self.peek_current().line}")

            return Grouping(expr)

        #if no token types are matched, raise a SyntaxError
        raise SyntaxError(f"Unexpected token '{self.peek_current().lexeme}' on line {self.peek_current().line}")

    
    #determines which type of statement to parse
    def statement(self):
        if self.find_match("FUN"):
            return self.function_declaration()

        if self.find_match("RETURN"):
            return self.return_statement()

        #checks for control flow statements
        #if statement
        if self.find_match("IF"):
            return self.if_statement()

        #while statement
        if self.find_match("WHILE"):
            return self.while_statement()

        #for statement
        if self.find_match("FOR"):
            return self.for_statement()

        #break is only allowed inside a loop
        if self.find_match("BREAK"):
            if self.loop_depth == 0:
                raise SyntaxError(f"Break outside loop on line {self.tokens[self.current - 1].line}")

            self.require("SEMICOLON", "Expected ';' after break")
            return BreakStmt()
        
        #if var, var statement
        if self.find_match("VAR"):
            return self.var_declaration()

        #if left_brace, block statement
        if self.find_match("LEFT_BRACE"):
            return self.block(self.tokens[self.current - 1])

        if self.find_match("RIGHT_BRACE"):
            brace = self.tokens[self.current - 1]
            raise SyntaxError(f"Unmatched '}}' on line {brace.line}")
        
        #print statement
        if self.find_match("PRINT"):
            return self.print_statement()

        #otherwise it is an expression statement
        return self.expression_statement()


    #parses a function name, its parameters, and its body
    def function_declaration(self):
        self.require("IDENTIFIER", "Expected function name")
        name = self.tokens[self.current - 1]
        self.require("LEFT_PAREN", "Expected '(' after function name")

        params = []
        if not self.check_for_token("RIGHT_PAREN"):
            while True:
                self.require("IDENTIFIER", "Expected parameter name")
                param = self.tokens[self.current - 1]
                if any(p.lexeme == param.lexeme for p in params):
                    raise SyntaxError(f"Duplicate parameter on line {param.line}")
                params.append(param)
                if not self.find_match("COMMA"):
                    break

        self.require("RIGHT_PAREN", "Expected ')' after parameters")
        self.require("LEFT_BRACE", "Expected '{' before function body")
        opening = self.tokens[self.current - 1]

        #a break inside a function cannot exit an outer loop
        previous_loop_depth = self.loop_depth
        self.loop_depth = 0
        self.function_depth += 1
        try:
            body = self.block(opening)
        finally:
            self.function_depth -= 1
            self.loop_depth = previous_loop_depth

        return FunctionStmt(name, params, body)


    #return is only allowed inside a function
    def return_statement(self):
        if self.function_depth == 0:
            raise SyntaxError(f"Return outside function on line {self.tokens[self.current - 1].line}")

        value = Literal(None)
        if not self.check_for_token("SEMICOLON"):
            value = self.expression()
        self.require("SEMICOLON", "Expected ';' after return")
        return ReturnStmt(value)


    # Requires a specific token or raises a syntax error
    def require(self, token_type, message):
        if not self.find_match(token_type):
            raise SyntaxError(f"{message} on line {self.peek_current().line}")


    #variable declarations in a body needs braces
    def control_body(self):
        if self.check_for_token("VAR") or self.check_for_token("FUN"):
            raise SyntaxError(f"Declaration requires braces on line {self.peek_current().line}")

        return self.statement()


    #parses an if statement and its optional else
    def if_statement(self):
        self.require("LEFT_PAREN", "Expected '(' after if")
        condition = self.expression()
        self.require("RIGHT_PAREN", "Expected ')' after if condition")

        then_branch = self.control_body()

        #else belongs to the nearest unmatched if
        else_branch = self.control_body() if self.find_match("ELSE") else None

        return IfStmt(condition, then_branch, else_branch)


    # Tracks loop nesting for break statements
    def loop_body(self):
        self.loop_depth += 1
        try:
            return self.control_body()
        finally:
            self.loop_depth -= 1


    #parses a while statement
    def while_statement(self):
        self.require("LEFT_PAREN", "Expected '(' after while")
        condition = self.expression()
        self.require("RIGHT_PAREN", "Expected ')' after while condition")

        return WhileStmt(condition, self.loop_body())


    #------Start AI CODE------
    #needed help debugging this portion of code

    #parses a for statement and converts it into a while loop
    def for_statement(self):
        self.require("LEFT_PAREN", "Expected '(' after for")

        #parse the optional initializer
        if self.find_match("SEMICOLON"):
            initializer = None
        elif self.find_match("VAR"):
            initializer = self.var_declaration()
        else:
            initializer = self.expression_statement()

        #a missing condition defaults to true
        condition = Literal(True)

        if not self.check_for_token("SEMICOLON"):
            condition = self.expression()

        self.require("SEMICOLON", "Expected ';' after for condition")

        #parse the optional increment
        increment = None

        if not self.check_for_token("RIGHT_PAREN"):
            increment = self.expression()

        self.require("RIGHT_PAREN", "Expected ')' after for clauses")

        body = self.loop_body()

        #add the increment to the end of the loop body
        if increment is not None:
            body = BlockStmt([body, ExpressionStmt(increment)])

        #convert the for loop into a while loop
        body = WhileStmt(condition, body)

        #run the initializer before the loop
        if initializer is not None:
            body = BlockStmt([initializer, body])

        return body
    #---end of AI code---

    #---start of AI code---
    #code was buggy - needed AI help fixing it
    #parses var name, with an optional initializer
    def var_declaration(self):
        if not self.find_match("IDENTIFIER"):
            raise SyntaxError(f"Expected variable name on line {self.peek_current().line}")

        name = self.tokens[self.current - 1]
        initializer = Literal(None)
        if self.find_match("EQUAL"):
            initializer = self.expression()

        if not self.find_match("SEMICOLON"):
            raise SyntaxError(f"Expected ';' after variable declaration on line {self.peek_current().line}")

        return VarStmt(name, initializer)


    #reads statements until the matching closing brace
    def block(self, opening_brace):
        statements = []
        while not self.check_for_token("RIGHT_BRACE"):
            if self.at_the_end():
                raise SyntaxError(f"Expected '}}' to close block opened on line {opening_brace.line}")

            try:
                statements.append(self.statement())
            except SyntaxError as e:
                self.had_error = True
                print(f"Syntax Error: {e}")
                self.synchronize(in_block=True)

        self.move_up()
        return BlockStmt(statements)
    #---end of AI code---


    #parses a print statement
    def print_statement(self):
        expr = self.expression()

        if not self.find_match("SEMICOLON"):
            raise SyntaxError(f"Expected ';' after print statement on line {self.peek_current().line}")

        return PrintStmt(expr)


    #parses an expression statement
    def expression_statement(self):
        expr = self.expression()

        if not self.find_match("SEMICOLON"):
            raise SyntaxError(f"Expected ';' after expression on line {self.peek_current().line}")

        return ExpressionStmt(expr)


    #skips tokens until the parser reaches the next statement
    def synchronize(self, in_block = False):
        while not self.at_the_end():
            token_type = self.peek_current().token_type
            if token_type == "SEMICOLON":
                self.move_up()
                return
            if token_type in ("PRINT", "VAR", "LEFT_BRACE"):
                return
            #let the block parser consume its own closing brace
            if in_block and token_type == "RIGHT_BRACE":
                return

            self.move_up()