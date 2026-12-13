from datetime import date,timedelta
def sessions(start,exam,availability):
    d=date.fromisoformat(start); end=date.fromisoformat(exam)
    if d>=end or not availability or any(type(k)!=int or k not in range(7) or type(v)!=int or v<=0 for k,v in availability.items()): raise ValueError("configuration")
    out=[]
    while d<end:
        if d.weekday() in availability: out.append((d.isoformat(),availability[d.weekday()]))
        d+=timedelta(days=1)
    return out
def allocate(minutes,weights):
    if type(minutes)!=int or minutes<0 or not weights or any(type(v)!=int or v<=0 for v in weights.values()): raise ValueError("budget")
    total=sum(weights.values())
    out={k:minutes*v//total for k,v in weights.items()}
    order=sorted(weights,key=lambda k:(-(minutes*weights[k]%total),k))
    for k in order[:minutes-sum(out.values())]: out[k]+=1
    return out
