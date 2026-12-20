'use strict'
// Each crop uses pixel coordinates from a local reference in the owner’s library.
// This file contains attribution and artist-selected points, never a baked photo.
window.guides = (() => {
  const inside = '../../../References/Cockpit-19/'
  const wall = '../../../References/AviationWall/'
  const tube = (key,time) => 'https://www.youtube.com/watch?v='+key+'&t='+time+'s'
  const delopt = 'https://www.delopt.co.in/wp-content/uploads/2022/10/up-front-control-panel.jpg'
  const front = tube('aneh4XkzOgY',206), front2 = tube('aneh4XkzOgY',208)
  const lima = tube('osG6GuHuBPg',187)
  const aircraft = 'https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg'
  const product = 'https://commons.wikimedia.org/wiki/File:Tejas_MFD_1.jpg'
  const d3 = inside+'DELOPT-panel.jpg'
  const flight = inside+'Frontlines-03m26s.png', flight2 = inside+'Frontlines-03m28s6.png'
  const proof = (name,kind,src,url,area,limit) => ({name,kind,src,url,area,limit})
  const archive = '../../../.research/hardware-h01/references/'
  const repost = 'https://pbs.twimg.com/media/Ev7VXfkWgAAXrdJ.jpg'
  const refs = {
    D3:proof('DELOPT · control head','Manufacturer',d3,delopt,[160,76,831,686],
      'The product photo establishes the key groups, shapes and lighted lettering. It does not identify the panel revision installed in every Mk1.'),
    Bench:proof('DELOPT · illuminated','Manufacturer · bench',archive+'DELOPT-stand.jpg','https://www.delopt.co.in/wp-content/uploads/2022/10/MF-UFCP-Test-Rig.jpg',[675,478,805,605],
      'Only 130 × 127 source pixels. The green legends, dark key bodies and multicolour display are visible. This bench photo cannot establish flight settings, brightness, exact hue or how goggles would respond.'),
    Sheet:proof('Alternate face','Reposted sheet',archive+'source-Ev7VXfkWgAAXrdJ.jpg',repost,[575,770,943,1148],
      'A reposted product sheet describes adjustable backlighting but shows a monochrome display and several right-hand keys without visible legends. The part number, date and installation are unknown. Use it for depth and variant comparison.'),
    Early:proof('Earlier oblique','Strategic Frontier · repost','../../../References/Cockpit-18/panel-oblique.jpg','https://pbs.twimg.com/media/Ev7VXePXAAIwnHw.jpg',[402,285,681,563],
      'Several right column keys also appear blank in this other image from the same post. The exposure, aircraft identity and date are unknown. The oblique photo supports shape and relative placement only.'),
    D3k:proof('DELOPT · nine keys','Manufacturer',d3,delopt,[200,319,389,510],
      'The face-on image resolves circular, triangular and rounded-square caps. Their depth and edge radius are estimates.'),
    D3b:proof('DELOPT · lower row','Manufacturer',d3,delopt,[202,504,786,671],
      'Compare the two dark controls, red centre, larger dark dials and amber-coloured lens. Detents, lens construction and exact lettering are uncertain.'),
    D3s:proof('DELOPT · side mount','Manufacturer',d3,delopt,[665,162,832,374],
      'A pale slotted fixing is visible outside the dark case. The screw material, slot angle and depth are artistic choices.'),
    F:proof('Frontlines · cockpit','Flight · 03:26',flight,front,[223,125,1133,643],
      'The flight frame supports the relationship between the control head, upper instruments and main displays. Exposure and viewpoint differ.'),
    Fk:proof('Frontlines · lower row','Flight · 03:26',flight,front,[553,219,893,385],
      'The three larger controls and small amber end element can be compared here. The image does not settle the two left switch mechanisms.'),
    Fl:proof('Frontlines · left display','Flight · 03:26',flight,front,[303,331,596,632],
      'The installed left unit shows the five split windows, square keys and dark round keys. The bottom edge is cropped.'),
    Flx:proof('Frontlines · left corner','Flight · 03:26',flight,front,[308,345,468,515],
      'The tall insert below the fixing and annular side buttons agree with the flight view. The engraving is clearer in the close-ups.'),
    Fr:proof('Frontlines · right display','Flight · 03:28',flight2,front2,[780,246,1117,544],
      'The stick and the control head hide part of the surround. The light rings and square buttons are more informative than the test graphics.'),
    A2:proof('IAF · right display','LIMA flight · 03:07',inside+'LIMA-03m07s5.jpg',lima,[839,827,1128,1080],
      'The number and arrangement of keys can be checked in a flying airframe. Reflections and blur limit conclusions about finish.'),
    U:proof('Udayblr · front panel','2016 exhibit · CC BY-SA 4.0','../../../References/Cockpit-18/Udayblr-2016.jpg',aircraft,[922,604,2517,1594],
      'A different configuration. Use it for the visible grouping around the square frames, especially the ear fixings and lower inserts.'),
    Ul:proof('Udayblr · left unit','2016 exhibit · CC BY-SA 4.0','../../../References/Cockpit-18/Udayblr-2016.jpg',aircraft,[1000,915,1538,1434],
      'The lower pair of tall controls is visible. Lighting and configuration differ from the flying examples.'),
    P:proof('Udayblr · square unit','Exhibit · CC BY-SA 4.0','../../../.research/mac-movement/inspect/mfd1.jpg',product,[1340,1205,1970,1810],
      'Navy signage and two taller units are present. The square unit is an analogy for control shapes. Its dimensions and labels cannot be transferred wholesale.'),
    C:proof('Display corner · figure 2','CNRE · page 3','../../../.research/hardware-h01/references/cnf-000.jpg','https://conference.ptu.ac.in/CNRE21/59.pdf#page=3',[148,123,432,341],
      'This photograph clarifies the + / CON / − and BRT markings. Its exact aircraft installation is unconfirmed. Compare the flight images alongside it.'),
    V08:proof('Aviation Wall · V08','Runway · 00:34',wall+'AW_00-34.jpg',tube('og2wUpurALo',34),[2280,965,3030,1618],
      'The warning triangle anchors the taper and lower row of heads. The model shoulder obscures more of the upper edge. Colour and head types are uncertain.'),
    V08w:proof('Aviation Wall · shoulder','Runway · 00:34',wall+'AW_00-34.jpg',tube('og2wUpurALo',34),[1008,331,3823,1781],
      'The moving photograph has a pronounced colour cast. Use placement and tonal relationships, not sampled paint values.'),
    V09:proof('Aviation Wall · V09','Runway · 00:39',wall+'AW_00-39.jpg',tube('og2wUpurALo',39),[522,754,1436,1501],
      'Look at the brighter collar, varied sheet tones and darker edge tabs. The existing model’s sheet count is an artistic simplification.'),
    V10:proof('Aviation Wall · V10','Runway · 00:41',wall+'AW_00-41.jpg',tube('og2wUpurALo',41),[42,697,1108,1534],
      'A second frame of the same pass shows the folded rear lip and exposed interior. The heat colour is a proposal.'),
    V10w:proof('Aviation Wall · rear quarter','Runway · 00:41',wall+'AW_00-41.jpg',tube('og2wUpurALo',41),[0,125,2234,1712],
      'Useful for relative value and area at aircraft scale. Crop, camera and sky reflection differ.')
  }
  const groups = [
    ['head','Control head',['panel','edge','keys','profile','legend','action','fixing']],
    ['bank','Knobs & switches',['stem','dial','grip']],
    ['display','Display frames',['glass','bezel','mount','bRight','bank','rake','glint','bFace','bLow','chart','bBottom']],
    ['seat','Pilot view',['pilot','sunSeat','detail']],
    ['body','Service panel',['plate','rivet','line','sill','nose']],
    ['metal','Rear metal',['metal','lip','aft','tail']],
    ['ab','Key trials',['studyprofile','studykeys','studyface','studybezel','studyrake']]
  ]
  const entry=(title,thumb,note,links)=>({title,thumb,note,links:links.split(' ')})
  const views={
    panel:entry('Up-front control panel','Full panel','The 38 keys use three different shapes. Compare their edge highlights, dark gaps and letter weight with the illuminated manufacturer panel.','D3 Bench Sheet Early F'),
    edge:entry('Control head at an angle','Oblique','The caps sit proud of individual wells. The LCD sits behind a continuous chamfer. Watch how their edges respond differently to light.','Sheet D3 Early F'),
    keys:entry('Nine-key cluster','Nine keys','Check the turn from the satin centre to the polished shoulder. The legend, shallow scratches and contact polish follow the key, clear of its black sleeve.','D3k D3 F'),
    profile:entry('Cap height and roll','Profile','A shallow crown produces a thin moving highlight. Deep black wells keep the keys separate when the face is oblique. Use Key trials for the two earlier profiles.','D3k D3'),
    legend:entry('Two-line legends','Lettering','Small alphabet groups belong on the plate. Numerals and secondary marks belong to the moulded keys. Their strokes are slimmer than in the first test.','D3 F'),
    action:entry('Key edges beside the glass','Across the keys','Look across the triangular arrow and round VAL and CAN faces toward the recessed LCD. The reflection is produced by the scene lights.','D3k Sheet D3'),
    fixing:entry('Panel attachment','Side fixing','A small slotted head sits behind the lip of the case. Compare the lip overlap and the different profiles of the plus and minus keys.','D3s D3'),
    stem:entry('Lower control bank','Lower row','Two short dark controls, three indexed knobs and a separate amber lens sit below the lower plate. The pointer angles are for appearance only.','D3b Fk D3 Early'),
    dial:entry('Dial skirts and ferrules','Knobs','The dial faces, fluted walls, flared skirts and narrow metal rings catch different highlights. Exact projection and flute count remain estimates.','D3b Fk'),
    grip:entry('Index marks and lamp','Amber lens','Look for the grid under the curved amber lens. The lamp preview changes only the indicator. It does not assert a fault or a real operating state.','D3b Fk'),
    glass:entry('Left display surround','Left display','Five square keys on each horizontal edge, four annular keys on each side and a separate set of corner controls. The graphic is an adjustable test pattern.','Fl Ul C'),
    bezel:entry('Left display corner','Upper left','The mounting screw belongs above the tall contrast insert. Look for the narrow dark reveal, smaller square faces and divided windows above them.','Flx C Ul'),
    mount:entry('Contrast insert and fixing','CON control','The + / CON / − strip has two shallow sloping ends. A slotted head sits in the raised mounting ear. The paddle profile is estimated.','C Flx P'),
    bRight:entry('Brightness wheel','BRT control','The projecting BRT control has a narrow base, a dark shoulder and a blue-grey fluted grip. The shallow screen rim keeps the print visible from an angle.','C A2 P'),
    bank:entry('Divided windows','Upper windows','The window bank sits behind the row of small square controls. Individual faces are subdivided where visible. The captions cannot be read confidently.','Fl F'),
    rake:entry('Side keys in grazing light','Grazing light','A thin metal rim sits below the dark centre of each side key. The raised mounting tab and the functional-looking insert have separate silhouettes.','Flx C'),
    glint:entry('Cover glass reflection','Glass reflection','A second lighting angle tests the cover and the small leader strokes. Compare the change in reflection with the stationary display artwork.','Fl F'),
    bFace:entry('Right display surround','Right display','Check the five upper and lower keys against the row at the top of the glass. The small window strip sits outboard.','A2 Fr U'),
    bLow:entry('Lower centre display','Centre','The control head and stick partly hide this display in the photographs. Repeating the square surround is provisional. The existing central screen plane stays in place.','P U F'),
    chart:entry('Centre display inspection','Bottom row','The camera sits between the stick and the centre panel. Its short lens exaggerates depth. Check the five keys and the gap above LOW on the test chart. Choose Plate only to isolate the fixed marks. Use Pilot view to judge visibility from the seat.','P U F'),
    bBottom:entry('Lower edge of left display','Lower edge','A shallow lower lip carries the five leader marks. The two lower corner paddles show only directional marks. Their centre captions remain unresolved.','Ul Fl P'),
    pilot:entry('From the pilot’s seat','Seat','The original r45 eye point and lens keep the framing comparable. Check the balance between keys, glass and three test displays at normal viewing distance.','F A2 U'),
    sunSeat:entry('Warm side light','In sunlight','A warmer light from the right and a broad sky reflection reveal the key profiles. Both versions use the same lighting setup. This is a studio sky approximation.','F U'),
    detail:entry('Panel from the eye point','Closer view','The camera turns from the same eye point for this tighter view. Compare the upper standby instrument with the left display and the adjacent control head.','F Fl D3'),
    plate:entry('Starboard access panel','Panel','Follow the sloping edge beneath the warning triangle. The heads follow the curved skin. The painted break and recessed edge are texture detail, so clay removes them.','V08 V08w'),
    rivet:entry('Painted fasteners','Fasteners','Look for a thin painted edge, an interruption of the paint near the seam and shallow highlights. Locations and head profiles are estimated from V08.','V08 V08w'),
    line:entry('Access seam at grazing incidence','Seam','The panel’s roughness and shallow normal change with lighting. The old crossing line is hidden only in this study.','V08 V08w'),
    sill:entry('Beneath the shoulder','Under the sill','This angle checks the upper edge where it disappears beneath the shoulder. The overlap remains stronger than in the reference.','V08 V08w'),
    nose:entry('Access panel at aircraft scale','In context','The panel should remain subordinate to the roundel and the major silhouette. The sample is confined to the starboard patch.','V08w V08'),
    metal:entry('Rear sheet finish','Sheet faces','Compare the broad satin faces with the narrower, brighter folded returns. A little warm discolouration interrupts the cool surface.','V09 V10'),
    lip:entry('Folded metal at grazing light','Rear lip','The folded edge is geometry. Fine directional texture and restrained colour variation remain separate from the moving highlight.','V10 V09'),
    aft:entry('Rear three-quarter view','Far side','Check that the darker underlaps continue round the rim. Deep interior detail is outside this sample.','V10 V09'),
    tail:entry('Rear finish at aircraft scale','In context','Look for a quieter transition from painted skin to metal. This local material test leaves the rest of the airframe on r45.','V10w V09'),
    studyprofile:entry('Early trials · cap depth','Side profile','Compare two earlier nine-key models in the same light. A has a low crown and B a higher, rounder shoulder. A informed the full control head. The surrounding keys here are still r45.','D3k D3'),
    studykeys:entry('Early trials · oblique view','Nine keys','The early studies share the same lettering. Inspect the bright edge and gap on VAL and CAN. These early trials predate the independent backlights.','D3k D3'),
    studybezel:entry('Early trials · display corner','Display keys','The first surround tests had seven top controls. A used lighter inserts. B tested a darker insert and a taller profile. The later H01 surround replaces the two end buttons with corner controls.','Flx Fl C'),
    studyrake:entry('Early trials · display key depth','Grazing light','Compare the height and rounding of the display keys. Their early corner fastening and surrounding features have since been revised. See Display frames for the selected design.','Flx C'),
    studyface:entry('Early trials · face-on view','Face-on','Front views alone make the two profiles look similar. The side view reveals the additional projection in B. The reference gives no precise depth.','D3k D3')
  }
  // [caption, reference x and y, model x and y], fractions of the visible crop.
  // Markers are activated only for their actual model view and source.
  const points={
    'panel.D3':[
      ['Round key',.119,.142,.155,.143],
      ['Triangular key',.206,.659,.239,.607],
      ['LCD surround',.791,.251,.779,.235],
      ['Red dial',.439,.907,.432,.865],
      ['Amber lens',.791,.907,.778,.864]],
    'panel.Bench':[['Left keypad',.252,.414,.24,.327],['Screen',.568,.459,.614,.414],['Bottom row',.596,.755,.598,.705]],
    'panel.Sheet':[['Numeric group',.136,.414,.24,.327],['Right column',.565,.247,.851,.235],['Side fixing',.72,.291,.912,.334],['Lower controls',.282,.919,.324,.864]],
    'edge.Sheet':[['Round key',.081,.257,.17,.225],['Numeric group',.136,.414,.264,.394],['Right column',.565,.247,.704,.125],['Arrow',.124,.673,.29,.744]],
    'panel.Early':[['Round key',.213,.156,.155,.144],['Right column',.774,.293,.851,.235],['Arrow',.3,.638,.239,.607],['End lens',.636,.87,.778,.864]],
    'keys.D3k':[['VAL',.191,.502,.27,.484],['0',.522,.499,.497,.493],['CAN',.857,.498,.741,.505],['Arrow',.522,.84,.504,.776]],
    'glass.Fl':[['Five split windows',.536,.154,.537,.052],['CON insert',.178,.306,.201,.149],['Square key',.52,.25,.505,.115],['Side key',.166,.55,.207,.414]],
    'bezel.Flx':[['Mounting ear',.364,.307,.294,.155],['CON',.29,.475,.222,.35],['First square key',.616,.367,.57,.284],['Round key',.259,.7,.243,.694]],
    'pilot.F':[['Round VAL key',.408,.174,.4,.437],['Red dial',.549,.422,.481,.582],['Split windows',.26,.483,.282,.399],['Left window',.097,.589,.15,.47],['Right window',.91,.54,.848,.467]],
    'stem.D3b':[['Down arrow',.167,.23,.288,.42],['Red dial',.434,.755,.473,.733],['Dark dial',.705,.761,.722,.727],['End lens',.84,.737,.843,.735]],
    'stem.Fk':[['Down arrow',.244,.389,.288,.42],['Red dial',.495,.747,.473,.733],['Dark dial',.745,.723,.722,.727],['End lens',.878,.71,.843,.735]],
    'grip.D3b':[['Left index',.587,.766,.265,.509],['Right index',.711,.761,.493,.495],['End lens',.84,.737,.675,.593]],
    'mount.C':[['Upper fixing',.151,.15,.501,.251],['Contrast mark',.117,.285,.339,.621]],
    'bRight.C':[['Upper fixing',.835,.162,.565,.143],['Knob face',.888,.276,.795,.411],['BRT mark',.88,.354,.669,.602],['Square key',.678,.261,.062,.414]],
    'plate.V08':[['Triangle',.707,.199,.758,.184],['Dark witness mark',.449,.304,.481,.276],['Yellow mark',.459,.457,.495,.467],['Stencil',.491,.62,.533,.664],['Lower edge',.43,.813,.527,.866]],
    'metal.V09':[['Rear edge',.145,.535,.118,.519],['Dark return',.354,.365,.231,.394],['Sheet',.586,.433,.448,.426],['Collar',.856,.435,.644,.444]]
  }
  return {groups,views,refs,points}
})()
