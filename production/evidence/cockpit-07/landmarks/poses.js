// V80 only. Each image is [file stem, authored frame, short label].
window.TEJAS_POSES = {
  stance: {
    label:"Stance", name:"Body height over the wheels", crop:[801,570,1060],
    first:["park",1,"Parked"], second:["unloaded",241,"Unloaded"],
    note:"Follow the fin, intakes and two plates marked 97 against the tyre contacts. The camera stays still while the body rises.",
    cue:"Fin tip at 4.400 and 4.636 Blender units."
  },
  nose: {
    label:"Nose leg", name:"Front support and main plates", crop:[825,432,760],
    first:["tyres",1,"Parked"], second:["extended",241,"Unloaded"],
    note:"Compare the exposed silver section below the paired lamp housings. Both nose tyres and the two mains stay at ground level.",
    cue:"Use the bottoms of the tyre meshes as landmarks."
  },
  return: {
    label:"Return", name:"After the full 673-frame sequence", crop:[824,484,785],
    first:["tyres",1,"Start"], second:["returned",673,"Return"],
    note:"Check that the nose support, plates and stance return. The front wheels finish half a turn from their initial orientation.",
    cue:"The parked pose repeats. The wheel rotation continues."
  },
  belly: {
    label:"Underside", name:"Door closure with tanks hidden", crop:[846,460,978],
    first:["doors",241,"Down"], second:["clean",337,"Stowed"],
    note:"Find both numbered main plates, the centre slots and the forward door seams. All four tyres should disappear in the stowed pose.",
    cue:"Presentation floor hidden in both views."
  },
  travel: {
    label:"Main gear", name:"Retraction and extension at matched frame offsets", crop:[800,458,1100],
    first:["inbound293",293,"Retracting"], second:["outbound513",513,"Extending"],
    note:"Follow the edge of the lower leaf beside each tyre. The gap is wider on extension. Use 1 and 2 to alternate between the two directions.",
    cue:"Both poses are 44 frames from the stowed hold."
  },
  port: {
    label:"Port brake", name:"Port airbrake and recess", crop:[787,502,877],
    first:["portShut",673,"Shut"], second:["portRaised",601,"Raised"],
    note:"Follow the slotted panel and two hinge tabs. Check the exposed diagonal against the fixed recess and the fin root.",
    cue:"The opposite panel is easier to see in Starboard brake."
  },
  starboard: {
    label:"Starboard brake", name:"Starboard airbrake and recess", crop:[810,509,885],
    first:["starboardShut",673,"Shut"], second:["starboardRaised",601,"Raised"],
    note:"Follow the eight panel openings, moving diagonal and fixed well. Compare this side against its own closed pose.",
    cue:"The two sides have different lighting and markings."
  }
};
