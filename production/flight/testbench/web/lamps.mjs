// Indications for the local test fixture only. Acknowledge applies to a
// particular set of missing fields, and cannot restore a missing reading.
const fields=["iasKt","altFt","headingDeg","pitchDeg","bankDeg","verticalSpeedFpm","rpmPct","fuelKg"];
const legs=["left","nose","right"];
export function missing(d) {
  return [
    ...fields.filter(key=>!Number.isFinite(d[key])),
    ...legs.filter(key=>!["down","up","transit"].includes(d.gear[key]))
  ];
}
export function annunciator() {
  let acknowledged="", current="";
  return {
    acknowledge() {acknowledged=current;},
    reset() {acknowledged=current="";},
    evaluate(state,data) {
      const powered=Boolean(state.panelPower);
      if (state.stage===1 || state.stage===3) {
        acknowledged=current="";
        const checking=state.stage===1;
        const testing=Boolean(state.lampTest);
        const lamps=[checking?"Starting":"Closing","Data check","Gear —","Canopy —","Brakes —"];
        const tones=["green","red","blue","amber","amber"];
        return {indicators:lamps.map((name,i)=>[!i || checking?name:"—",
          testing || checking && state.stageTick>=i*10?tones[i]:i?"off":"amber"]),
          warning:testing,canAck:false,noted:false,testing,powered,missing:[]};
      }
      const testing=Boolean(state.lampTest && powered);
      const unavailable=missing(data);
      current=powered?unavailable.join("|"):"";
      if (acknowledged!==current) acknowledged="";
      const noted=Boolean(acknowledged);
      const signal=!current?"Data OK":unavailable.length===fields.length+legs.length?"Signal lost":"Partial loss";
      const moving=legs.some(key=>data.gear[key]==="transit");
      const unknown=legs.filter(key=>unavailable.includes(key)).length;
    const gear=unknown?(moving?"Gear moving · "+unknown+" unknown":"Gear —"):
      legs.every(key=>data.gear[key]==="down")?"Gear down":
        legs.every(key=>data.gear[key]==="up")?"Gear up":moving?"Gear moving":"Gear —";
      const label=testing?"Lamp test":!powered?"Power off":!state.brightness?"Displays dimmed":
        !state.hudPower?"HUD off":!state.hudLevel?"HUD dimmed":"Power on";
      const indicators=[
        [label,"green"],
        [signal,!current?"green":noted?"amber":"red"],
        [gear,gear==="Gear down"?"green":gear==="Gear up"?"blue":"amber"],
        [state.canopyTravel>0?"Canopy open":"Canopy shut",state.canopyTravel>0?"amber":"off"],
        [state.airbrakeTravel>0?"Brakes out":"Brakes in",state.airbrakeTravel>0?"amber":"off"]
      ];
      if (state.canopyTravel>0 && state.canopyTravel<1) indicators[3][0]="Canopy moving";
      if (state.airbrakeTravel>0 && state.airbrakeTravel<1) indicators[4][0]="Brakes moving";
      return {
        indicators:indicators.map(([name,tone],i)=>[
          !powered && i?"—":name,
          !powered?"off":testing?["green","red","blue","amber","amber"][i]:tone
        ]),
        warning:Boolean(testing || (current && !noted)),
        canAck:Boolean(current && !noted && !testing),noted,testing,powered,
        missing:unavailable
      };
    }
  };
}
