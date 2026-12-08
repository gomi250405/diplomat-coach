#!/usr/bin/env python3
"""큰 교재 PDF(수백 MB)를 예인 쪽 Claude가 읽을 수 있는 조각으로 쪼갠다.

만드는 것 (출력 폴더 안):
  조각/<이름>_p0001-0010.pdf   쪽 범위별 작은 PDF (기본 10쪽, 4MB 넘으면 저해상도로 다시 그림)
  텍스트/<이름>_p0001-0010.txt 같은 범위의 쪽별 텍스트 ("=== p.12 ===" 표시). 스캔본이면 비어 있음
  색인.csv                     쪽마다: 조각 파일, 텍스트 유무, 제목 후보, 문항 번호 후보
  색인_조각.md                 조각마다 한 줄: 쪽 범위, 단원 후보, 문항 번호 범위 (참고_08 9절에 붙일 초안)

교재 내용은 저장소에 넣지 않는다. 출력은 드라이브에만 올린다.

사용:
  python3 -I scripts/split_textbook.py 교재.pdf --name 황종휴_스텝2_미시 --out ./out
  옵션: --pages 10 (조각당 쪽 수)  --max-mb 4 (조각 최대 크기)  --dpi 120 (다시 그릴 때 해상도)
필요: pypdf, Pillow, poppler-utils(pdftotext, pdftoppm)
"""
import argparse
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    sys.exit("pypdf가 필요해: pip install pypdf")

HEAD_RE = re.compile(
    r"(제\s*\d+\s*[장절편강부]|\bchapter\s*\d+|\bpart\s*\d+|\d+\s*강\b|step\s*\d|\d+\s*순환|"
    r"미시|거시|국제경제|국제무역|국제금융|소비자|생산자|시장|게임|일반균형|후생|IS-?LM|AD-?AS|"
    r"성장|실업|인플레|환율|통화|재정)",
    re.I,
)
# 줄 맨 앞 문항 번호: "12.", "12)", "문제 12", "[12]", "#12", "Q12"
Q_RE = re.compile(r"^\s*(?:문제\s*|문항\s*|Q\.?\s*|#|\[)?(\d{1,3})\s*(?:[.)\]]|번)\s*\S")


def need(cmd):
    if not shutil.which(cmd):
        sys.exit(f"{cmd}가 필요해 (poppler-utils 설치: brew install poppler / apt install poppler-utils)")


def page_text(pdf, n):
    r = subprocess.run(["pdftotext", "-layout", "-f", str(n), "-l", str(n), pdf, "-"],
                       capture_output=True, text=True, errors="replace")
    return r.stdout


def analyze(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    heads = []
    for l in lines[:12]:  # 쪽 윗부분에서만 제목 후보
        if HEAD_RE.search(l) and len(l) <= 40 and l not in heads:
            heads.append(l)
    qs = []
    for l in lines:
        m = Q_RE.match(l)
        if m:
            q = int(m.group(1))
            if 0 < q < 300 and q not in qs:
                qs.append(q)
    return heads[:3], qs


def write_chunk(reader, start, end, path):
    w = PdfWriter()
    for i in range(start - 1, end):
        w.add_page(reader.pages[i])
    with open(path, "wb") as f:
        w.write(f)


def rerender(src_pdf, start, end, path, dpi):
    """크기가 큰 조각(대개 고해상도 스캔)을 회색조 JPEG로 다시 그려 PDF로 묶는다."""
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-jpeg", "-jpegopt", "quality=70",
                        "-f", str(start), "-l", str(end), src_pdf, os.path.join(td, "p")], check=True)
        files = sorted(os.listdir(td))
        imgs = [Image.open(os.path.join(td, f)).convert("L") for f in files]
        imgs[0].save(path, save_all=True, append_images=imgs[1:], resolution=dpi)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--name", required=True, help="파일 이름 앞부분 (예: 황종휴_스텝2_미시)")
    ap.add_argument("--out", default="./out")
    ap.add_argument("--pages", type=int, default=10)
    ap.add_argument("--max-mb", type=float, default=4.0)
    ap.add_argument("--dpi", type=int, default=120)
    a = ap.parse_args()
    need("pdftotext")
    need("pdftoppm")

    reader = PdfReader(a.pdf)
    total = len(reader.pages)
    os.makedirs(os.path.join(a.out, "조각"), exist_ok=True)
    os.makedirs(os.path.join(a.out, "텍스트"), exist_ok=True)

    rows, chunk_rows = [], []
    for start in range(1, total + 1, a.pages):
        end = min(start + a.pages - 1, total)
        stem = f"{a.name}_p{start:04d}-{end:04d}"
        pdf_path = os.path.join(a.out, "조각", stem + ".pdf")
        write_chunk(reader, start, end, pdf_path)
        mb = os.path.getsize(pdf_path) / 1e6
        rerendered = False
        if mb > a.max_mb:
            rerender(a.pdf, start, end, pdf_path, a.dpi)
            mb = os.path.getsize(pdf_path) / 1e6
            rerendered = True

        txt_parts, c_heads, c_qs, scanned = [], [], [], 0
        for n in range(start, end + 1):
            t = page_text(a.pdf, n)
            has_text = len(re.sub(r"\s", "", t)) >= 30
            scanned += 0 if has_text else 1
            heads, qs = analyze(t) if has_text else ([], [])
            txt_parts.append(f"=== p.{n} ===\n{t.strip()}\n")
            rows.append([n, stem, "텍스트" if has_text else "스캔", " / ".join(heads),
                         " ".join(map(str, qs))])
            for h in heads:
                if h not in c_heads:
                    c_heads.append(h)
            c_qs += qs
        with open(os.path.join(a.out, "텍스트", stem + ".txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(txt_parts))
        kind = "스캔" if scanned == end - start + 1 else ("일부 스캔" if scanned else "텍스트")
        qrange = f"{min(c_qs)}~{max(c_qs)}" if c_qs else ""
        chunk_rows.append([stem, f"{start}-{end}", kind, f"{mb:.1f}MB" + (" (다시 그림)" if rerendered else ""),
                           " / ".join(c_heads[:3]), qrange])
        print(f"{stem}: {kind}, {mb:.1f}MB{' 다시 그림' if rerendered else ''}", flush=True)

    with open(os.path.join(a.out, "색인.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["쪽", "조각", "형식", "제목 후보", "문항 번호 후보"])
        w.writerows(rows)
    with open(os.path.join(a.out, "색인_조각.md"), "w", encoding="utf-8") as f:
        f.write(f"# {a.name} 조각 색인 (총 {total}쪽, 자동 추출 — 제목·문항 번호는 후보일 뿐 확인 필요)\n\n")
        f.write("| 조각 | 쪽 | 형식 | 크기 | 단원 후보 | 문항 번호 후보 |\n|---|---|---|---|---|---|\n")
        for r in chunk_rows:
            f.write("| " + " | ".join(r) + " |\n")
    print(f"끝: {total}쪽 → 조각 {len(chunk_rows)}개 ({a.out})")


if __name__ == "__main__":
    main()
