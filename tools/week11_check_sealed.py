"""Known-answer check of the aggregated 805-person constructed fixture."""
def planted(card,rows):
    if card == 'IS27':
        assert len(rows)==4
        for r,(roster,w,n) in zip(rows,[(1,2,400),(1,3,400),(2,2,160),(2,3,160)],strict=True):
            sign=1 if w==2 else -1
            if (int(r['roster']),int(r['wave']),int(r['n']))!=(roster,w,n) or any(abs(float(r[k])-sign)>1e-8 for k in ('estimate','lower','upper')):
                raise ValueError('Invented income and standing comparison differs')
        return
    if card not in {'MNP2','TRS1'} or not rows or any(int(r['n'])<11 for r in rows):
        raise ValueError('Invalid fixture or group size')
    by={int(r['cell']):r for r in rows}
    if len(rows)!=len(by): raise ValueError('Duplicate fixture metric')
    if card=='MNP2':
        if set(by)!=set(range(1,21)) or sum(int(by[i]['n']) for i in range(1,10))!=805 or sum(int(by[i]['n']) for i in range(16,19))!=805 or float(by[19]['estimate'])<=.10 or int(by[19]['product_like'])!=3:
            raise ValueError('Constructed high-third association or partition did not reproduce')
    else:
        if set(by)!=set(range(1,22)) or any(int(r['n'])!=805 for r in rows) or float(by[21]['estimate'])<=.05 or float(by[21]['pair_est'])<=.05 or int(by[21]['reading'])!=3 or int(by[21]['pair_reading'])!=3:
            raise ValueError('Constructed trait-purpose advantage did not reproduce')
