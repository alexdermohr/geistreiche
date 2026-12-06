"""Native editable Scratch scripts for the existing hero and Paketgans.

The shared controller owns the map, position, collision and reward state.
A child's Scratch program produces route coordinates, never a verdict or reward.
No custom block interpreter, experience points or additional game state.
"""

VARS = ['GansAnfrage', 'GansKnoten', 'GansIndex', 'GansMeldung']
LISTS = ['GansWegpunkte']
PHASE = 'Parcours'


def hero_script(q, map_ready, side):
    """Attach to the existing hero sprite, not a second representation.

    Costumes and sounds are editable in the normal Scratch tabs.  The shared
    map still controls the hero's position and selected base costume.
    """
    h = q.procedure('Meine Begrüßung', [
        q.say('Hallo! Bereit für ein Abenteuer?', 2),
        q.repeat(2, [
            q.new('looks_changeeffectby', {'CHANGE': 25}, {'EFFECT': ['COLOR', None]}),
            q.wait(.15),
            q.new('looks_cleargraphiceffects'),
            q.wait(.15),
        ]),
    ], 650, 40)
    q.mark(h, 'Dein Held: Ändere den Satz und die Wiederholung. Zeichne dein eigenes Kostüm im Kostüme-Tab. Füge bei Bedarf einen Klang hinzu. Teste deine Begrüßung auf der Karte.')
    active = q.both(map_ready(), q.eq(q.var('Auswahl'), 0))
    if side == 2:
        active = q.both(active, q.both(q.eq(q.var('Hotseat'), 1), q.eq(q.var('Partei'), 2)))
    else:
        active = q.both(active, q.either(q.eq(q.var('Hotseat'), 0), q.eq(q.var('Partei'), 1)))
    q.hat('event_whenthisspriteclicked', [q.iff(active, [q.call('Meine Begrüßung')])], 650, 480)


def route_script(q):
    """Attach to the existing Paketgans. Adapted from the PR #5 native route.

    Row-major field numbers 1..35 describe positions, not opcodes. The child's
    own ordinary Scratch blocks may create any valid sequence of waypoints.
    """
    def node():
        return q.var('GansKnoten')
    def waypoint(delta):
        return [q.change('GansKnoten', delta), q.add('GansWegpunkte', node())]
    h = q.procedure('Meine Route', [
        q.set('GansKnoten', q.plus(q.var('PX'), q.times(7, q.minus(q.var('PY'), 1)))),
        q.repeat(2, [q.call('Ein Feld nach rechts')]),
    ], 650, 40)
    q.mark(h, 'Die Gans soll das Ziel rechts unten erreichen. Ergänze native Scratch-Blöcke: Wiederhole, eigene Blöcke, Bedingungen. Prüfe jeden Weg auf der Karte. Das Startprogramm ist absichtlich noch nicht fertig.')
    for i, (direction, delta) in enumerate([('rechts', 1), ('unten', 7), ('links', -1), ('oben', -7)]):
        h = q.procedure('Ein Feld nach ' + direction, waypoint(delta), 1050, 40 + i * 160)
        q.mark(h, 'Feldnummern: sieben Spalten. Nachbarfelder müssen auf der Karte wirklich benachbart sein.')
    ready = q.both(q.eq(q.var('Phase'), PHASE), q.eq(q.var('GansAnfrage'), 0))
    q.hat('event_whenthisspriteclicked', [q.iff(ready, [
        q.set('GansAnfrage', -1),
        q.clear('GansWegpunkte'),
        q.call('Meine Route'),
        q.set('GansAnfrage', 1),
    ])], 650, 420)


def reset(g):
    b = g['b']
    return [b.set('GansAnfrage', 0), b.clear('GansWegpunkte'),
            b.set('GansMeldung', 'Gans anklicken · Meine Route im Editor ändern.')]


def run_plan(g, valid):
    """Controller consumes the path using its existing collision predicate.

    Use inside the existing Parcours phase, after initializing the shared maze.
    Each valid step moves the actual existing Paketgans through PX/PY.
    Incorrect paths stop at the first fault; no hidden teleport or automatic win.
    The controller may reset PX/PY/Schritte for a new practice attempt.
    """
    b, v, eq, gt, both, not_ = [g[k] for k in ('b', 'v', 'eq', 'gt', 'both', 'not_')]
    def node(): return v('GansKnoten')
    def goal(): return both(eq('PX', 7), eq('PY', 5))
    return [b.iff(eq('GansAnfrage', 1), [
        b.set('GansMeldung', ''), b.set('GansIndex', 1),
        b.iff(gt('GansIndex', b.llen('GansWegpunkte')), [
            b.set('GansMeldung', 'Dein Programm enthält noch keinen Weg.')
        ], [
            b.iff(b.gt(b.llen('GansWegpunkte'), b.minus(v('Schrittlimit'), v('Schritte'))), [
                b.set('GansMeldung', 'Dein Weg hat zu viele Schritte.')
            ], [
                b.repeat(b.llen('GansWegpunkte'), [
                    b.iff(both(eq('GansMeldung', ''), not_(goal())), [
                        b.set('GansKnoten', b.item('GansWegpunkte', v('GansIndex'))),
                        b.iff(both(b.gt(node(), 0), b.lt(node(), 36), b.eq(node(), b.round(node()))), [
                            b.set('NX', b.plus(1, b.mod(b.minus(node(), 1), 7))),
                            b.set('NY', b.plus(1, b.floor(b.div(b.minus(node(), 1), 7)))),
                            b.iff(valid(), [
                                b.set('PX', v('NX')), b.set('PY', v('NY')),
                                b.change('Schritte', 1), b.wait(.15)
                            ], [
                                b.iff(b.eq(b.plus(b.mathop('abs', b.minus(v('NX'), v('PX'))),
                                                  b.mathop('abs', b.minus(v('NY'), v('PY')))), 1),
                                      [b.set('GansMeldung', 'Stopp: Mauer blockiert den Weg.')],
                                      [b.set('GansMeldung', 'Stopp: Kein Nachbarfeld.')])
                            ])
                        ], [b.set('GansMeldung', 'Stopp: Feld liegt außerhalb der Karte.')]),
                        b.change('GansIndex', 1)
                    ])
                ])
            ])
        ]),
        b.iff(eq('GansMeldung', ''), [
            b.iff(goal(), [b.set('GansMeldung', 'Ziel erreicht!')],
                  [b.set('GansMeldung', 'Noch nicht am Ziel. Verbessere Meine Route.')])
        ]),
        b.set('GansAnfrage', 0)
    ])]