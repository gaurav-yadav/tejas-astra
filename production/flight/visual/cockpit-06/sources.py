from pathlib import Path
import json

# Revision and source identities are independent of image dimensions.
V80='09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd'
direct={'base':'reference cabinbase','r1':'r1 details','r2':'r2 portraits',
        'r3':'close weave','r4':'daylight phone unmarked','r5':'markings','r5y':'amber'}
reopened={'installed':('daylight-copy','r5'),'full':('daylight-copy','r5'),
          'selected':('selected-copy','r5y'),'final':('selected-copy','r5y'),
          'used':('used-copy','r6'),'satin':('satin-copy','r6b')}

def verify_capture(gallery,folder,row):
    if row.get('source')!=V80:
        raise ValueError('Unexpected V80 source digest')
    if folder in reopened:
        filename,revision=reopened[folder]
        audit=json.loads((Path(gallery)/(filename+'.json')).read_text())
        if audit.get('revision')!=revision or audit.get('source')!=V80:
            raise ValueError('Unexpected saved study revision')
        if row.get('revision')!='reopen' or not audit.get('study') or row.get('study')!=audit['study']:
            raise ValueError('Saved study hash mismatch')
    else:
        revision=row.get('revision')
        if folder not in direct.get(revision,'').split() or 'study' in row:
            raise ValueError(f'Unexpected capture folder {folder} for {revision}')
