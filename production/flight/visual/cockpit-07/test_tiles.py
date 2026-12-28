"""Run with Python and NumPy alone. No image files or Blender session required."""
import unittest

import numpy as np

from tile_checks import BOXES, atlas, validate


def readbacks(packet):
    tiles = list(packet[:768].reshape(3,256,256,4))
    tiles.extend([packet[768:896,:128], packet[768:896,128:], packet[896:1024,:128]])
    faces = [np.flipud(t).astype(np.float32)/255 for t in tiles]
    for face in faces:
        face[..., 3] = 1
    return faces, np.flipud(packet[1024:]).astype(np.float32)/255


class Tiles(unittest.TestCase):
    def test_two_states_and_each_isolated_change(self):
        a = atlas()
        np.testing.assert_array_equal(a, atlas(0))
        self.assertFalse(a[896:1024,128:].any())
        old = validate(a, *readbacks(a))
        self.assertEqual(old['pixels'], 311296)
        self.assertEqual(len(set(old['faces']+[old['hud']])), 7)
        b = atlas(1)
        faces, hud = readbacks(b)
        new = validate(b, [im.ravel() for im in faces], hud.ravel())
        self.assertGreater(new['marks'], old['marks'])
        for i, key in enumerate(BOXES):
            single = atlas(1, only=key)
            result = validate(single, *readbacks(single))
            for j in range(7):
                idx = new if i==j else old
                self.assertEqual((result['faces']+[result['hud']])[j], (idx['faces']+[idx['hud']])[j])
            with self.assertRaisesRegex(ValueError, key):
                validate(single, *readbacks(a))

    def test_orientation_channels_and_stale_pixels(self):
        packet = atlas(1)
        for axis in (0,1,2):
            faces, hud = readbacks(packet)
            faces[1] = np.flip(faces[1],axis)
            with self.assertRaisesRegex(ValueError, 'centre'):
                validate(packet, faces, hud)
        faces, hud = readbacks(packet)
        with self.assertRaisesRegex(ValueError, 'hud'):
            validate(packet, faces, hud[::-1])
        faces[3], faces[4] = faces[4], faces[3]
        with self.assertRaisesRegex(ValueError, 'standby'):
            validate(packet, faces, hud)
        for value in (np.nan, 254/255):
            faces, hud = readbacks(packet)
            faces[5][0,0,3] = value
            with self.assertRaisesRegex(ValueError, r'engine atlas \(0,1023\) A'):
                validate(packet, faces, hud)

    def test_bad_shapes_and_alpha(self):
        packet = atlas()
        faces, hud = readbacks(packet)
        for args in [(packet[:1024],faces,hud), (packet,faces[:-1],hud),
                     (packet,faces,hud.ravel()[:-1]), (packet,faces,hud.astype(np.uint8))]:
            with self.assertRaises(ValueError):
                validate(*args)
        hud[..., 3] = 1
        with self.assertRaisesRegex(ValueError, 'hud .* A'):
            validate(packet, faces, hud)


if __name__ == '__main__':
    unittest.main()
