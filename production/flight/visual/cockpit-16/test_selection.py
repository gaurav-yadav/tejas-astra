"""Pilot inventory and parenting checks with in-memory records only."""
import unittest
from unittest.mock import patch

import selection


ROOT, CANOPY, EYE = 'TJ • Root', 'CTRL_TJ_Canopy', 'Review • Eye'
RIM, CHILD = 'SM_TJ_CapRim_R', 'SM_TJ_V1_SillBreaks_R'
PADS = {'SM_TJ_ShoulderPad_L', 'SM_TJ_ShoulderPad_R'}
RETIRED = {'SM_TJ_In_' + k for k in (
    'KeypadButtons', 'KeyCollars', 'KeyMarks', 'Keys_left', 'Keys_centre', 'Keys_right',
    'EndCaps_left', 'EndCaps_centre', 'EndCaps_right')}


def names(single, paired='', prefix='SM_TJ_'):
    return {prefix + n for n in single.split()} | {
        prefix + n + '_' + side for n in paired.split() for side in 'LR'}


MOVING = names('AftFrame Canopy CanopyArchLiner CapEdgeDetails_L In_ArchFixings '
               'In_VisorMount_C In_Visor_C', 'CapRim In_VisorMount In_Visor') | {CHILD}
RAILS = names('AftFrameSeal CanopyArch CanopyInnerBead', 'CanopyFlange CanopyLiner CanopyRail')


def layout(art):
    fixed = names('AftDeck Bow Brow CabinGlassEdge Coaming GlareShield Headrest Screen Seat '
                  'SillPad0 SillPad1 Tub', 'CabinAftLayer CabinSide DeckTrim RearCushionEdge '
                  'SeatRail SillJoint Sill TubSide') | set(art)
    fixed |= names('Carrier CentreReturn CombinerFoot Crest CrownLink CushionBacking Display_centre '
                   'Display_left Display_right Fascia Frame_centre Frame_left Frame_right HeadCorners '
                   'KeypadHousing Lip LowerBead LowerReturn PadBinding Projector RearCover RearFront '
                   'RearTop Shade StandbyReturns_L TopRails', 'BraceFlanges Brace ConsoleRail '
                   'CrownBushing CrownUpright GlassEdge HeadCheek HousingSide InnerRail RearInset '
                   'RearReturn RearRuns ShoulderKeys ShoulderRail ShoulderTrim Sidebox Standby '
                   'WindowStrip', 'SM_TJ_In_')
    fixed |= {'H01 • ' + n for n in (
        'Control head fixings', 'Crowned keys A', 'Five split windows', 'Outer captive wells',
        'Recessed optical mask', 'Recesses and retainers', 'Reeded test lens', 'Short controls and bushings',
        'Strip keys L', 'Strip keys R', 'Surrounding 29 keys', 'Three indexed dials')}
    fixed |= {f'H01 • {side}  /  {n}' for side in ('left', 'centre', 'right') for n in (
        'BRT wheel', 'Eight annular keys', 'Shelf and fixings', 'Ten square keys', 'Three rockers', 'optical flange')}
    trim = names('AftCoaming BowSeal ScreenToe ShelfBreak0 ShelfBreak1 ShelfBreak2',
                 'Lining0 Lining1 Lining2 Lining3 TubEdge')
    items = {key: dict(type=kind, parent=parent) for group, kind, parent in (
        (fixed, 'MESH', ROOT), (trim, 'CURVE', ROOT), (MOVING, 'MESH', CANOPY),
        (RAILS, 'CURVE', CANOPY), ([ROOT], 'EMPTY', None), ([CANOPY], 'EMPTY', ROOT),
        ([EYE], 'CAMERA', ROOT)) for key in group}
    items[CHILD]['parent'] = RIM
    return items


def manifests():
    """Keep final triangle counts and representative overrides from each revision."""
    def parts(prefix, atlas=None, **counts):
        fields = dict(atlas=atlas) if atlas else {}
        return {prefix + n: dict(triangles=t, **fields) for n, t in counts.items()}

    inner = 'SM_TJ_In_'
    old = parts('', AftBank_L=2780, AftBank_R=5900, Footwell_L=2560, Footwell_R=2560,
                PowerGrip=10344, RailInsert_L=1812, RailInsert_R=1812, SidePanel_L=7548,
                SidePanel_R=7644, ToePad_L=1140, ToePad_R=1140)
    lower = parts('SM_TJ_', Bolster_L=7008, Bolster_R=7008, Cushion=10028)
    lower.update(parts(inner, Boot=2172, BootBand=1212, CentreGrip=1752, ConsoleReturn_L=748,
                       ConsoleReturn_R=748, CushionSeam=4168, GripCap=2716, GripCrown=2360,
                       GripPlinth=1232, LapEdge_L=2856, LapEdge_R=2856, LapTab_L=2548, LapTab_R=1512,
                       PanLoop=3856, ShoulderWeb_L=2606, ShoulderWeb_R=2336, SideHem_L=2204,
                       SideHem_R=2204, ThumbRest=6212))
    upper = parts('SM_TJ_', 'C10', Backrest=6388, HeadPad=5900, SeatSide_L=1734,
                  SeatSide_R=1734, ShoulderPad_L=3286, ShoulderPad_R=3286)
    upper.update(parts(inner, 'C10', Adjuster_L=1400, Adjuster_R=1400, HeadBorder=2240,
                       NeckFold_L=2124, NeckFold_R=2124, TrimPanel_L=766, TrimPanel_R=766,
                       WebSlider_L=1844, WebSlider_R=1844))
    upper.update(parts(inner, 'C09', LapTab_L=3112, LapTab_R=2128))
    upper.update(parts(inner, 'C11', SillLiner_L=3030, SillLiner_R=3158))
    revision = parts(inner, 'C08', AftBank_R=8240) | parts(inner, 'C09', GripCap=3126)
    current = parts(inner, 'C08', AftBank_R=8236)
    sheets = {f'sheet{i}': str(i) for i in range(10)}
    return {8: dict(parts=old), 9: dict(parts=lower), 10: dict(parts=upper),
            12: dict(parts=revision), 14: dict(parts=current, aircraft_sha256=selection.V85,
                                               maps={'fixture': sheets})}


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.records = manifests()
        self.art = {'SM_TJ_In_' + k for k in self.records[8]['parts']}
        self.art.update(self.records[9]['parts'], self.records[10]['parts'])
        self.items = layout(self.art)
        self.records[7] = dict(members=sorted((set(self.items) - PADS) | RETIRED))
        self.enterContext(patch.object(selection, 'record',
            lambda path: self.records[int(path.parent.name.split('-')[-1])]))

    def test_named_roster(self):
        roster = selection.roster()
        self.assertEqual(roster, sorted(self.items))
        self.assertEqual(len(roster), 212)
        self.assertTrue(PADS.issubset(roster) and RETIRED.isdisjoint(roster))

    def test_prefix_only_selection(self):
        prior = self.records[7]['members']
        prefixed = {n for n in prior if n.startswith('SM_TJ_In_')}
        self.assertEqual(len(prefixed.intersection(selection.roster())), 110)
        self.assertEqual(prefixed.difference(selection.roster()), RETIRED)
        self.records[7]['members'] = sorted(prefixed)
        with self.assertRaisesRegex(ValueError, 'historical membership'):
            selection.roster()

    def test_art_names_and_overrides(self):
        parts, sheets = selection.art()
        self.assertEqual(set(parts), self.art)
        self.assertEqual(len(parts), 50)
        self.assertEqual(parts['SM_TJ_In_LapTab_L'], dict(atlas='C09', triangles=3112))
        self.assertEqual(parts['SM_TJ_In_GripCap']['triangles'], 3126)
        self.assertEqual(parts['SM_TJ_In_AftBank_R']['triangles'], 8236)
        self.assertEqual(sheets, {f'sheet{i}.png': str(i) for i in range(10)})

    def test_wrong_art_with_unchanged_totals(self):
        upper = self.records[10]['parts']
        swaps = [('SM_TJ_HeadPad', 'SM_TJ_In_Fake')] + [(p, 'SM_TJ_Seat') for p in PADS]
        for original, fake in swaps:
            with self.subTest(original=original), patch.dict(upper):
                upper[fake] = upper.pop(original)
                with self.assertRaisesRegex(ValueError, 'missing artwork'):
                    selection.art()

    def test_extra_or_substituted_mesh(self):
        for missing in (None, *sorted(PADS)):
            with self.subTest(missing=missing):
                items = self.items.copy()
                items['SM_TJ_In_Fake'] = dict(type='MESH', parent=ROOT)
                if missing:
                    del items[missing]
                with self.assertRaisesRegex(ValueError, 'membership'):
                    selection.hierarchy(items)

    def test_nested_rim(self):
        self.assertEqual(selection.hierarchy(self.items), sorted(MOVING | RAILS))
        with patch.dict(self.items[RIM], parent=ROOT), self.assertRaisesRegex(ValueError, 'canopy descendants'):
            selection.hierarchy(self.items)
        self.items[CHILD]['parent'] = CANOPY
        with self.assertRaisesRegex(ValueError, 'nested canopy rim'):
            selection.hierarchy(self.items)

    def test_compensating_reparent(self):
        self.items['SM_TJ_Bow']['parent']=CANOPY
        self.items['SM_TJ_Canopy']['parent']=ROOT
        with self.assertRaisesRegex(ValueError,'parent or type substitution'):
            selection.hierarchy(self.items)

    def test_substitution_within_roster(self):
        parts=self.records[10]['parts']
        parts['SM_TJ_Bow']=parts.pop('SM_TJ_HeadPad')
        with self.assertRaisesRegex(ValueError,'missing artwork'):
            selection.art()

    def test_cycle_or_detached_rim(self):
        for parent in (CHILD, RIM, 'absent'):
            with self.subTest(parent=parent):
                self.items[RIM]['parent'] = parent
                with self.assertRaisesRegex(ValueError, 'detached or cyclic'):
                    selection.hierarchy(self.items)


class ReplayTests(unittest.TestCase):
    def setUp(self):
        full = dict(neighbors=['sweep', 'cushion', 'carrier'], samples=111)
        local = dict(neighbors=['cushion', 'carrier'], samples=111)
        self.full = dict(centre=full, throttle=full, studio=dict(framing=[1, 3]))
        self.local = dict(centre=local, throttle=local, studio=dict(framing=[1, 3]))
        self.members = ['carrier', 'cushion']

    def test_omitted_scenery_is_expected(self):
        selection.check_replay(self.full, self.local, self.members)

    def test_missing_frame(self):
        self.local['studio']['framing'].pop()
        with self.assertRaisesRegex(ValueError, 'framing'):
            selection.check_replay(self.full, self.local, self.members)

    def test_missing_neighbor(self):
        for name in ('centre', 'throttle'):
            with self.subTest(part=name), self.assertRaisesRegex(ValueError, name):
                data = dict(self.local)
                data[name] = dict(data[name], neighbors=['carrier'])
                selection.check_replay(self.full, data, self.members)


if __name__ == '__main__':
    unittest.main()
