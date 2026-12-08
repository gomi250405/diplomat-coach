"""스캔본 교재 조각에서 「문제 NNN」 탭(어두운 바탕에 흰 글씨)을 OCR로 읽어 쪽별 문제 번호를 찍는다.
사용: python3 -I scripts/ocr_problem_tabs.py <조각.pdf> <조각 시작 쪽>  → "쪽 번호..." 줄
필요: poppler(pdftoppm), tesseract + kor, Pillow. step2 거시·미시 탭 위치(쪽 폭의 7~18%)에 맞춰 둠 — 다른 책은 위치를 확인하고 고칠 것.
결과를 모아 scripts/make_problem_index.py로 참고_10 한 줄을 만든다."""
import sys,subprocess,re,os,tempfile
from PIL import Image,ImageOps
pdf=sys.argv[1]; start=int(sys.argv[2])
with tempfile.TemporaryDirectory() as td:
  subprocess.run(['pdftoppm','-r','150','-gray','-png',pdf,f'{td}/p'],check=True)
  for i,f in enumerate(sorted(x for x in os.listdir(td) if x.startswith('p'))):
    im=Image.open(f'{td}/{f}').convert('L'); w,h=im.size
    px=im.load(); bands=[]; inb=None
    wins=[range(int(w*a),int(w*b),3) for a,b in ((.07,.12),(.12,.18))]
    for y in range(h):
      m=min(sum(px[x,y] for x in r)/len(r) for r in wins)
      if m<140 and inb is None: inb=y
      elif m>=140 and inb is not None:
        if y-inb>12: bands.append((inb,y))
        inb=None
    qs=[]
    for a,b in bands:
      c=ImageOps.invert(im.crop((int(w*.03),a,int(w*.35),b))); c=c.resize((c.width*2,c.height*2)); c.save(f'{td}/c.png')
      t=subprocess.run(['tesseract',f'{td}/c.png','-','-l','kor','--psm','7'],capture_output=True,text=True).stdout
      qs+=re.findall(r'(\d{3})',t)
    print(start+i,' '.join(qs),flush=True)
