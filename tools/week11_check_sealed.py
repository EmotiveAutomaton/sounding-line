"""Known-answer check of the aggregated 805-person constructed fixture."""
def planted(card,rows):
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
