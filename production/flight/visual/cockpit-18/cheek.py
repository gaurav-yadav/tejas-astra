"""V86 forward bolster study, in model mm.

The DDR 2019 view looks down from higher up. The amount of exposed console
and the two shoulder curves are provisional art estimates.
"""


def apply(parts, amount=1.):
    """Sculpt fresh C09 shapes in place once. Use 0 for stock or .5 for half."""
    if not 0. <= amount <= 1.:
        raise ValueError('Expected a bolster amount between 0 and 1')
    if not amount:
        return parts

    pairs = [(side, parts['SM_TJ_Bolster_' + side], parts['SM_TJ_In_SideHem_' + side])
             for side in 'LR']
    for side, pad, hem in pairs:
        sign = 1 if side == 'L' else -1
        for shape in (pad, hem):
            for i, (x, y, z) in enumerate(shape.vertices):
                # Start ahead of the gathered strap exits. Keep the whole
                # row above the cushion joint fixed as well as the base.
                if x <= 3020. or z <= 2270.:
                    continue
                u = (x - 3020.) / (3146.5 - 3020.)
                v = min(1., (z - 2270.) / 85.)
                weight = amount * v*v*(3. - 2.*v)

                # Port already dips beside the grip. Delay that side's fall
                # into the end roll, starting the broader starboard arc sooner.
                fall = u*u*(u if side == 'L' else 2. - u)
                taper = u*u*(3. - 2.*u)
                span = sign*y - 164.

                # Above the wall each section shares one affine transform.
                # The binding, welt and thread follow the crown's slight tilt
                # while retaining their original relief against the cloth.
                inward = .16 * span * taper
                down = (25. + .06*span) * fall
                shape.vertices[i] = (x, y - sign*weight*inward, z - weight*down)

        # A slight bulge across the final crown avoids a collinear row
        # when Blender triangulates the rolled cap at the new angle.
        from forms import planar
        _,size,start,count=pad.solids[0]
        face=start+count-1
        if size!=2950 or set(pad.faces[face])!=set(range(size-50,size)):
            raise ValueError('Unexpected bolster end section')
        first=size-50+18
        rise=amount*abs(pad.vertices[first+14][1]-pad.vertices[first][1])*.022
        for j in range(1,14):
            x,y,z=pad.vertices[first+j]
            pad.vertices[first+j]=(x,y,z+rise*(1.-((j-7)/7)**2))
        pad.uvs[face]=planar([(x,sign*y,z) for x,y,z in
                              (pad.vertices[j] for j in pad.faces[face])])
    return parts
