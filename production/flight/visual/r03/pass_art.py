"""Whole-aircraft material coverage over the selected form study."""
PARENT='19d67bde6bbd8be94fb7b24b8c2ef44231fac41c33b2b2dafaf74669026487c7'
SCOPE='Cabin, gear wells and supports, outside paint and rear metal. Packed wing and fin satin maps. Colour and sheen are visual estimates.'
def apply():
    import cabin_coverage,gear_coverage,exterior_coverage,satin
    result=dict(cockpit=cabin_coverage.apply(),gear=gear_coverage.apply(),
                exterior=exterior_coverage.apply(),shared=satin.apply())
    assert not result['gear']['held']
    return result
