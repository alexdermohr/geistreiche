"""Exercise emitted native-block semantics with a small recording test builder.

This is a test double only, not a game runtime. The real Scratch VM must
also execute the emitted blocks after integration.
"""
import unittest
from itertools import product
from schutzgeister import (
    LOGIC_KIND, LOGIC_PROMPTS, LOGIC_A_MIN, LOGIC_A_MAX,
    logic_workshop, logic_solution, logic_rule, logic_parameters_valid, logic_question,
    PATTERN_KIND, PATTERN_PROMPTS, PATTERN_VALUES, pattern_workshop, pattern_solution, pattern_parameters_valid, pattern_question,
)


class RecordingBlocks:
    def __init__(self, a=2, parity=1, slot=1, swap=1):
        self.vars = {"GeistA":a, "GeistB":parity}
        self.a, self.parity, self.slot, self.swap = a, parity, slot, swap
    def v(self,n): return lambda: self.vars[n]
    def _value(self,x): return x() if callable(x) else x
    def set(self,n,x): return lambda: self.vars.__setitem__(n,self._value(x))
    def change(self,n,x): return lambda: self.vars.__setitem__(n,self.vars[n]+self._value(x))
    def _binary(self,a,b,f): return lambda:f(self._value(a),self._value(b))
    def eq(self,a,b): return self._binary(a,b,lambda x,y:x==y)
    def gt(self,a,b): return self._binary(a,b,lambda x,y:x>y)
    def lt(self,a,b): return self._binary(a,b,lambda x,y:x<y)
    def both(self,a,b): return self._binary(a,b,lambda x,y:x and y)
    def either(self,a,b): return self._binary(a,b,lambda x,y:x or y)
    def plus(self,a,b): return self._binary(a,b,lambda x,y:x+y)
    def minus(self,a,b): return self._binary(a,b,lambda x,y:x-y)
    def times(self,a,b): return self._binary(a,b,lambda x,y:x*y)
    def join(self,a,b): return self._binary(a,b,lambda x,y:str(x)+str(y))
    def rep(self,op,**kw):
        assert op=="operator_mod"
        return self._binary(kw["NUM1"],kw["NUM2"],lambda x,y:x%y)
    def rand(self,a,b):
        if (a,b)==(LOGIC_A_MIN,LOGIC_A_MAX): return self.a
        if (a,b)==(1,3): return self.slot
        # First 1..2 random in workshop chooses parity, subsequent one swaps.
        return self.parity if "GeistArt" not in self.vars else self.swap
    def iff(self,c,yes,no=None):
        return lambda:self.run(yes if self._value(c) else no or [])
    def repeat(self,count,items):
        return lambda:[self.run(items) for _ in range(self._value(count))]
    def run(self,items):
        for command in items: command()


class LogicGhostTest(unittest.TestCase):
    def test_all_rules_and_permutations(self):
        for a,p,slot,swap in product(range(LOGIC_A_MIN,LOGIC_A_MAX+1),(1,2),(1,2,3),(1,2)):
            with self.subTest(a=a,p=p,slot=slot,swap=swap):
                b=RecordingBlocks(a,p,slot,swap)
                b.run(logic_workshop(b))
                self.assertEqual(b.vars["GeistArt"],LOGIC_KIND)
                self.assertEqual((b.vars["GeistA"],b.vars["GeistB"]),(a,p))
                self.assertTrue(logic_parameters_valid(b)())
                b.run(logic_question(b))
                options=[b.vars["GeistWahl"+str(i)] for i in (1,2,3)]
                self.assertEqual(len(set(options)),3)
                expected=[n for n in options if n>2*a and n%2==p-1]
                self.assertEqual(len(expected),1)
                self.assertEqual(b.vars["GeistErwartet"],expected[0])
                self.assertEqual(logic_solution(b)(),expected[0])
                self.assertEqual(options[slot-1],expected[0])
                self.assertEqual(b.vars["GeistRichtig"],slot)
                self.assertIn(b.vars["GeistFrage"],LOGIC_PROMPTS)
                wrong=[n for n in options if n!=expected[0]]
                self.assertEqual(sorted((n>2*a,n%2==p-1) for n in wrong),[(False,True),(True,False)])
                for n in options:
                    self.assertEqual(logic_rule(b,lambda:n)(),n==expected[0])

    def test_bad_parameters(self):
        for a,p in [(1,1),(10,2),(2.5,1),(3,0),(3,3),(3,1.5)]:
            self.assertFalse(logic_parameters_valid(RecordingBlocks(a,p))())

    def test_prompt_count(self):
        self.assertEqual(len(set(LOGIC_PROMPTS)),16)


class PatternGhostTest(unittest.TestCase):
    def test_native_default_loop(self):
        b=RecordingBlocks()
        b.run(pattern_workshop(b))
        self.assertEqual(b.vars["GeistArt"],PATTERN_KIND)
        self.assertEqual(b.vars["GeistErwartet"],11)

    def test_all_patterns(self):
        for a,step,slot in product(PATTERN_VALUES,PATTERN_VALUES,(1,2,3)):
            with self.subTest(a=a,step=step,slot=slot):
                b=RecordingBlocks(a,step,slot)
                self.assertTrue(pattern_parameters_valid(b)())
                b.run(pattern_question(b))
                self.assertEqual(b.vars["GeistFrage"],f"Tanz: {a}, {a+step}, {a+2*step}, ?")
                self.assertIn(b.vars["GeistFrage"],PATTERN_PROMPTS)
                self.assertEqual(b.vars["GeistSoll"],a+3*step)
                self.assertEqual(pattern_solution(b)(),a+3*step)
                opts=[b.vars["GeistWahl"+str(i)] for i in (1,2,3)]
                self.assertEqual(set(opts),{a+2*step,a+3*step,a+4*step})
                self.assertEqual(opts[slot-1],a+3*step)

    def test_invalid_pattern(self):
        for a,step in [(0,1),(1,0),(6,2),(2,6),(2.5,2),(1,1.5)]:
            self.assertFalse(pattern_parameters_valid(RecordingBlocks(a,step))())


if __name__=="__main__":
    unittest.main()