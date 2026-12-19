"""Two unbroken scene ranges on selected visual 28. Only review cameras."""
SECTIONS=[
 ('cross',145,192,'Turn and lamps'),
 ('rollR',193,240,'Upright and rise'),
 ('retractR',241,337,'Fold · starboard'),
 ('extendL',469,565,'Return · port'),
 ('rollL',566,617,'Settle'),
 ('cross',618,657,'Roll to rest')]
FRAMES=[v for _,a,b,_ in SECTIONS for v in range(a,b+1)]
def lens(f):return next(k for k,a,b,_ in SECTIONS if a<=f<=b)
