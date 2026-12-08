"""ocr_problem_tabs.py 출력(쪽 번호... 줄들)을 「201 p9 · 202 p11 ...」 한 줄로 만든다. 번호가 거꾸로 가거나 15 넘게 튀면 OCR 오류로 보고 버린다.
사용: python3 scripts/make_problem_index.py ocr결과.txt"""
import sys
pairs=[]
for l in open(sys.argv[1]):
    p=l.split()
    if len(p)>1:
        for q in p[1:]: pairs.append((int(p[0]),int(q)))
# keep longest increasing by number & page
out=[];last=0
for pg,q in pairs:
    if q<200: continue
    if q>last and (not out or q-out[-1][1]<=15): out.append((pg,q)); last=q
    elif not out: pass
print(' · '.join(f'{q} p{pg}' for pg,q in out))
print(len(out),'개', file=sys.stderr)
