"""Resolve the complete V85 station from the five incremental art receipts."""
import station


def require(ok,label):
    if not ok:
        raise ValueError(f'V85 transfer mismatch or unsafe path: {label}')


def inventories(records,rim):
    old,seat,cabin,revision,now=records
    forms,geometry=station.forms,station.geometry
    for record in records:
        for key in ('v80','phase7','approval'):
            require(record[key]==now[key],key)
    for i,record in enumerate(records[:-1]):
        revision_key=f'v{81+i}'
        for later in records[i+1:]:
            require(record['aircraft_sha256']==later[revision_key],revision_key)
    require(now['v81']==geometry.V81 and now['v82']==rim.upper.V82 and
            now['v83']==station.controls.V83 and now['v84']==station.V84,'base identities')
    require(revision['regions']['original']==old['maps'] and
            revision['maps']==dict(C08=revision['maps']['C08'],**cabin['maps']),'V84 source maps')
    require(now['regions']['original']==revision['maps'] and
            now['maps']==dict(cabin['maps'],C08=now['maps']['C08'],C09=now['maps']['C09']),
            'V85 source maps')
    require(old['maps']['tj_c08_light']==revision['maps']['C08']['tj_c08_light']==
            now['maps']['C08']['tj_c08_light'],'light map')
    # Preserve the mesh from the last receipt mentioning each part, e.g.
    # the V84 cap and the V85 boot, while using V85's final packed sheets.
    control=dict(old,parts=dict(old['parts']),maps=now['maps']['C08'])
    lower=dict(seat,parts=dict(seat['parts']))
    for record,names in ((revision,station.controls.NAMES),(now,station.NAMES)):
        require(set(record['parts'])==set(names),'changed objects')
        for key,item in record['parts'].items():
            if key in geometry.NAMES:
                require(item['atlas']=='C09' and key not in rim.upper.LAP,key)
                lower['parts'][key]=item
            else:
                name=key.removeprefix(forms.PREFIX)
                require(name in forms.NAMES and item['atlas']=='C08' and
                        item['motion']==('power grip' if key==station.POWER else 'fixed'),key)
                control['parts'][name]=item
    # The C10 lap edits still derive from the original C09 sheet. Only the
    # final material lookup changes to the three reworked upholstery tiles.
    interior=dict(cabin,maps=dict(cabin['maps'],C09=now['maps']['C09']))
    return control,lower,interior
