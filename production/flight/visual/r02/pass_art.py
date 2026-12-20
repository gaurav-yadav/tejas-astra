"""Visual 02. Add separate trials to the actual reopened 01 branch only."""
import choices, behind_seat, gear_shape, shoulder_shape
PARENT='e78f8b85e4040ab3f4dd2ea30df7de7048e7d4840fa082ac9c156d48e22a197a'
SCOPE='Raised rear cover, main outer rim, shoulder return and both B surface choices.'
def apply():
    art=dict(finish=choices.apply(),cockpit=behind_seat.apply(),
             gear=gear_shape.apply(),exterior=shoulder_shape.apply())
    assert len(art['gear']['created'])==2,art['gear']
    return art
