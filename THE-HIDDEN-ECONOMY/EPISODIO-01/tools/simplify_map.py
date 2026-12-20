import json,re,sys
p=sys.argv[1]
d=json.load(open(p))
out=[]
for sub in re.findall(r'M[^M]*',d['land']):
    closed=sub.endswith('Z')
    pts=[tuple(map(int,m)) for m in re.findall(r'(-?\d+),(-?\d+)',sub)]
    keep=[]
    for q in pts:
        if not keep or abs(q[0]-keep[-1][0])+abs(q[1]-keep[-1][1])>=2: keep.append(q)
    if len(keep)<4: continue
    xs=[a for a,b in keep];ys=[b for a,b in keep]
    if (max(xs)-min(xs))*(max(ys)-min(ys))<200: continue
    if min(xs)<=-50 and max(xs)>=4050 and min(ys)<=-50 and max(ys)>=4050 and len(keep)<=5: continue
    out.append('M'+'L'.join(f'{a},{b}' for a,b in keep)+('Z' if closed else ''))
d['land']=''.join(out)
json.dump(d,open(p,'w'))
print(len(d['land']))
