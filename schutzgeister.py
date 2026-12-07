"""Native Scratch block emitters for the first new Schutzgeist: Logikgeist.

Python runs only at build time. The Scratch project evaluates and displays
the rule with native operators, and keeps only immutable rule parameters
at a guarded site. No separate runtime or interpreter.
"""

LOGIC_KIND = 4
LOGIC_A_MIN = 2
LOGIC_A_MAX = 9
LOGIC_PARITIES = (1, 2)  # 1 = gerade, 2 = ungerade
LOGIC_PROMPTS = tuple(
    f"Größer als {2*a} UND {word}"
    for a in range(LOGIC_A_MIN, LOGIC_A_MAX + 1)
    for word in ("gerade", "ungerade")
)


def logic_rule(b, number):
    """Emit the actual editable two-condition Scratch rule.

    number is a factory: each reporter must have exactly one Scratch parent.
    """
    return b.both(
        b.gt(number(), b.times(b.v("GeistA"), 2)),
        b.eq(
            b.rep("operator_mod", NUM1=number(), NUM2=2),
            b.minus(b.v("GeistB"), 1),
        ),
    )


def logic_workshop(b):
    """Editable native template, not a pre-computed answer lookup.

    Scan the four numbers surrounding an even threshold. Exactly one
    candidate is both greater and of the requested parity.
    """
    return [
        b.set("GeistA", b.rand(LOGIC_A_MIN, LOGIC_A_MAX)),
        b.set("GeistB", b.rand(1, 2)),
        b.set("GeistArt", LOGIC_KIND),
        b.set("GeistErwartet", 0),
        # Short intermediate values make the complete AND condition readable
        # on a small Scratch workspace without changing the native rule.
        b.set("Grenze", b.times(b.v("GeistA"), 2)),
        b.set("Parität", b.minus(b.v("GeistB"), 1)),
        b.set("Zahl", b.minus(b.v("Grenze"), 1)),
        b.repeat(4, [
            b.set("Rest", b.rep("operator_mod", NUM1=b.v("Zahl"), NUM2=2)),
            b.iff(b.both(b.gt(b.v("Zahl"), b.v("Grenze")),
                         b.eq(b.v("Rest"), b.v("Parität"))), [
                b.set("GeistErwartet", b.v("Zahl")),
            ]),
            b.change("Zahl", 1),
        ]),
    ]


def logic_solution(b):
    """Canonical native referee: first qualifying number above threshold."""
    return b.plus(
        b.times(b.v("GeistA"), 2),
        b.minus(3, b.v("GeistB")),
    )


def logic_parameters_valid(b):
    """Bound editable inputs to the documented puzzle family."""
    a = lambda: b.v("GeistA")
    return b.both(
        b.both(b.gt(a(), LOGIC_A_MIN-1), b.lt(a(), LOGIC_A_MAX+1)),
        b.both(
            b.eq(b.rep("operator_mod", NUM1=a(), NUM2=1), 0),
            b.either(b.eq(b.v("GeistB"), 1), b.eq(b.v("GeistB"), 2)),
        ),
    )


def logic_question(b):
    """Emit native prompt + three shuffled options.

    The two distractors each fulfil exactly one of the conditions;
    neither is a meaningless nearby random number.
    """
    threshold = lambda: b.times(b.v("GeistA"), 2)
    right = lambda: b.v("GeistSoll")
    wrong_small = lambda: b.minus(threshold(), b.minus(b.v("GeistB"), 1))
    wrong_parity = lambda: b.plus(threshold(), b.v("GeistB"))
    def assign(order):
        values = (right, wrong_small, wrong_parity)
        return [b.set("GeistWahl"+str(i+1), values[j]()) for i,j in enumerate(order)]

    def choices(first, second):
        return b.iff(b.eq(b.rand(1,2),1), assign(first), assign(second))

    return [
        b.set("GeistSoll", logic_solution(b)),
        b.iff(b.eq(b.v("GeistB"),1), [
            b.set("GeistFrage", b.join(b.join("Größer als ",threshold())," UND gerade")),
        ], [
            b.set("GeistFrage", b.join(b.join("Größer als ",threshold())," UND ungerade")),
        ]),
        b.set("GeistRichtig", b.rand(1,3)),
        b.iff(b.eq(b.v("GeistRichtig"),1), [
            choices((0,1,2),(0,2,1)),
        ], [
            b.iff(b.eq(b.v("GeistRichtig"),2), [
                choices((1,0,2),(2,0,1)),
            ], [
                choices((1,2,0),(2,1,0)),
            ]),
        ]),
    ]

# A dance pattern is an arithmetic progression, but children produce it
# with a native repeat/change algorithm, not a precomputed answer table.
PATTERN_KIND = 5
PATTERN_VALUES = range(1, 6)
PATTERN_PROMPTS = tuple(
    f"Tanz: {a}, {a+step}, {a+2*step}, ?"
    for a in PATTERN_VALUES for step in PATTERN_VALUES
)


def pattern_workshop(b):
    return [
        b.set("GeistA", 2),
        b.set("GeistB", 3),
        b.set("GeistArt", PATTERN_KIND),
        b.set("Zahl", b.v("GeistA")),
        b.repeat(3, [b.change("Zahl", b.v("GeistB"))]),
        b.set("GeistErwartet", b.v("Zahl")),
    ]


def pattern_solution(b):
    # Independent reference, not a repeat of the editable child's loop.
    return b.plus(b.v("GeistA"), b.times(3, b.v("GeistB")))


def pattern_parameters_valid(b):
    def valid(n):
        return b.both(b.both(b.gt(b.v(n), 0), b.lt(b.v(n), 6)),
                      b.eq(b.rep("operator_mod", NUM1=b.v(n), NUM2=1), 0))
    return b.both(valid("GeistA"), valid("GeistB"))


def pattern_prompt(b):
    # Generate the actual sequence with a native loop from the stored rule.
    return [b.set("Zahl", b.v("GeistA")), b.set("GeistFrage", "Tanz: "),
        b.repeat(3, [
            b.set("GeistFrage", b.join(b.join(b.v("GeistFrage"), b.v("Zahl")), ", ")),
            b.change("Zahl", b.v("GeistB")),
        ]),
        b.set("GeistFrage", b.join(b.v("GeistFrage"), "?"))]


def pattern_question(b):
    # Three distinct next-term candidates, including the repeated last term.
    return [b.set("GeistSoll", pattern_solution(b)), *pattern_prompt(b),
        b.set("GeistRichtig", b.rand(1, 3)),
        b.iff(b.eq(b.v("GeistRichtig"), 1),
              [b.set("GeistWahl1", b.v("GeistSoll")),
               b.set("GeistWahl2", b.minus(b.v("GeistSoll"), b.v("GeistB"))),
               b.set("GeistWahl3", b.plus(b.v("GeistSoll"), b.v("GeistB")))],
              [b.iff(b.eq(b.v("GeistRichtig"), 2),
                     [b.set("GeistWahl1", b.minus(b.v("GeistSoll"), b.v("GeistB"))),
                      b.set("GeistWahl2", b.v("GeistSoll")),
                      b.set("GeistWahl3", b.plus(b.v("GeistSoll"), b.v("GeistB")))],
                     [b.set("GeistWahl1", b.minus(b.v("GeistSoll"), b.v("GeistB"))),
                      b.set("GeistWahl2", b.plus(b.v("GeistSoll"), b.v("GeistB"))),
                      b.set("GeistWahl3", b.v("GeistSoll"))])])]
