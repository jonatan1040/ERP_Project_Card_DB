class Parent():
    #__shared_state = {}
    def __init__(self):
        #self.__dict__ = self.__shared_state
        self.valueA = 5

    def changeA(self, newval):
        self.valueA = newval

    def getA(self):
        print(f"value A in Parent is {self.valueA}")


class Child(Parent):
    def __init__(self):
        super().__init__()
        self.valueB = 10

    def Calculate(self):
        self.result = self.valueB + self.valueA
        print(self.result)

    def getA(self):
        print(f"value A in Child is {self.valueA}")

class BigChild(Parent):
    def __init__(self):
        super().__init__()

    def chngA(self):
        self.valueA = 10
        #self.changeA(10)
        print(f"value A in BigChild is {self.valueA}")


class MainProgram():
    def __init__(self):
        self.parent = Parent()
        self.child = Child()
        self.bigchild = BigChild()

        self.bigchild.valueA = 10
        self.parent.valueA = 10
        print(self.child.valueA)

foobar=MainProgram()