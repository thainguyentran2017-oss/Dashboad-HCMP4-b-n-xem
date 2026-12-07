# Báo cáo Kết quả 3KPI → DATA.k3[M] (Summary by Route + Công cụ trưng bày SPVB + CCTB Khách hàng theo từng dòng CCTB)
# đồng thời cập nhật DATA.kkh[M] theo từng dòng Kệ (KH có 2 kệ = 2 dòng); tuần chưa được công ty chấm của Bình Hồng giữ kết quả dashboard tự chấm
import openpyxl, json, sys, collections
SRC, M = sys.argv[1], sys.argv[2]; P = '/home/claude/sdo-de.html'
s = open(P, encoding='utf8').read(); i = s.index('const DATA = ') + 13; j = s.index(';</script>', i); D = json.loads(s[i:j])
CC = {c: k for k, c in enumerate(D['custCodes'])}; RI = {r['code']: k for k, r in enumerate(D['routes'])}
wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
st = lambda v: '' if v is None else str(v).strip()
def cid(kh, name):
  if kh not in CC: CC[kh] = len(D['custCodes']); D['custCodes'].append(kh); D['custInfo'].append([name, '', '', '', '']); print('new KH', kh)
  return CC[kh]
unk = collections.Counter()
# 1) Summary by Route
S = []
for r in wb['Summary by Route'].iter_rows(min_row=5, values_only=True):
  if st(r[7]) != 'Presell': continue
  ri = RI.get(st(r[5]))
  if ri is None: unk[st(r[5])] += 1; continue
  S.append([ri, 1 if st(r[8]) == 'Đạt' else 0, 1 if st(r[9]).startswith('Đạt') else 0, int(r[10] or 0), int(r[11] or 0), int(r[12] or 0)])
# 2) SPVB
WHY, TY = [], []
def ix(L, v):
  if v not in L: L.append(v)
  return L.index(v)
A = []
for r in wb['Công cụ trưng bày SPVB'].iter_rows(min_row=6, values_only=True):
  kh = st(r[9]).upper()
  if not kh.startswith('CT'): continue
  ri = RI.get(st(r[6]))
  if ri is None: unk[st(r[6])] += 1; continue
  t = st(r[17]) + ((' ' + st(r[18])[3:]) if st(r[17]) == 'VC' and st(r[18]) else '')
  wk = []
  for w in range(5):
    b = 33 + 13 * w; kq = st(r[b + 8])
    if kq not in ('Đạt', 'Rớt'): wk.append(None); continue
    fl = sum(1 << k for k in range(8) if st(r[b + k]) == '1')
    wk.append([1 if kq == 'Đạt' else 0, fl, ix(WHY, st(r[b + 9]))])
  A.append([cid(kh, st(r[10])), ri, ix(TY, t), 1 if st(r[32]) == 'Đạt' else 0, int(float(st(r[27]) or 0)), wk, st(r[19]), st(r[31])])
# 3) Kệ KH
ws = wb['CCTB Khách hàng']; R = list(ws.iter_rows(values_only=True)); H = [str(x or '') for x in R[4]]; hx = H.index
KF = ['Không chụp ảnh', 'Hình ASO Đóng cửa', 'Không chụp ảnh CCTB', '_Non-Compliance', 'Ảnh không chuẩn', 'Chưa Đạt Vị trí', 'Trưng bày còn SP đối thủ', 'TB Không đầy ngăn']
K = []
for r in R[5:]:
  kh = st(r[hx('Ma KH')]).upper()
  if not kh.startswith('CT'): continue
  ri = RI.get(st(r[hx('Ma SalesRoute')]))
  if ri is None: unk[st(r[hx('Ma SalesRoute')])] += 1; continue
  wk = []
  for w in range(1, 6):
    kq = st(r[hx('Kết quả Trưng bày Tuần %d' % w)])
    if kq not in ('Đạt', 'Rớt'): wk.append(None); continue
    fl = sum(1 << k for k, nm in enumerate(KF) if st(r[hx(next(h for h in H if h.startswith('Tuần %d' % w) and nm in h))]) == '1')
    url = st(r[hx('Tuần %d - Link hình URL 1' % w)]); pid = url.split('id=')[-1].rstrip('#') if 'id=' in url else ''
    wk.append([1 if kq == 'Đạt' else 0, fl, ix(WHY, st(r[hx('Tuần %d - Lý do Không đạt' % w)])), pid])
  K.append([cid(kh, ''), ri, st(r[hx('Muc Chuong Trinh')]), 1 if st(r[hx('KQ Đạt TB tháng')]) == 'Đạt' else 0, int(float(st(r[hx('Số lần đạt TB/ tháng')]) or 0)), wk])
D.setdefault('k3', {})[M] = {'s': S, 'a': A, 'k': K, 'why': WHY, 'ty': TY, 'wd': [w for w in range(5) if any(x[5][w] for x in A + K)]}
# 4) kkh theo từng dòng kệ
old = {}
for x in D.get('kkh', {}).get(M, []): old.setdefault(x[0], x)
REA = [nm.replace('_', '').strip() for nm in KF]
for p in D.get('kkhPh', {}).get(M, []):
  if p[5] == 'n081': p[3] = 1; p[4] = ''   # CT00655522 25/11: ~36 mặt SPVB tính chồng lớp → đạt theo tiêu chí công ty
NK = []
for c, ri, lv, ok, n, wk in K:
  w5 = [None if v is None else v[0] for v in wk]; why = ['' if v is None or v[0] else ', '.join(REA[k] for k in range(8) if v[1] >> k & 1) or WHY[v[2]] for v in wk]
  o = old.get(c)
  if o and D['routes'][ri]['npp'] == 'BINH HONG':
    for w in range(5):
      if w5[w] is None and o[5][w] is not None: w5[w] = o[5][w]; why[w] = o[6][w]
  if M == '2026-11' and D['custCodes'][c] == 'CT00655522': w5[3] = 1; why[3] = ''
  nd = sum(1 for v in w5 if v == 1); NK.append([c, ri, nd, 1 if nd >= 3 else 0, lv, w5, why])
if M in D.get('kkh', {}) or '--kkh' in sys.argv: D['kkh'][M] = NK
else: print('kkh giữ nguyên (tháng chưa có Kệ KH)')
print('routes', len(S), 'SPVB', len(A), 'Kệ KH dòng', len(K), 'KH', len({x[0] for x in K}), 'tuần có KQ', D['k3'][M]['wd'], 'unknown', dict(unk))
print('BH kệ đạt tháng', sum(x[3] for x in NK if D['routes'][x[1]]['npp'] == 'BINH HONG'), '/', sum(1 for x in NK if D['routes'][x[1]]['npp'] == 'BINH HONG'))
s = s[:i] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[j:]; open(P, 'w', encoding='utf8').write(s); print('applied', len(s))
