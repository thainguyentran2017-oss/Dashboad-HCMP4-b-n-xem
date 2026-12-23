# Kiểm tra BẮT BUỘC trước khi nạp ảnh Kệ KH / trước khi ghi "Ảnh trùng".
# Dùng: python3 kkh_check.py meta.tsv   (mỗi dòng: mã KH <tab> thời gian <tab> đường dẫn ảnh)
# Thoát mã 1 nếu: ảnh rỗng/chưa tải xong, hoặc một file ảnh bị gán cho 2 KH (thường do trang DMS mới chưa tải xong, script chụp lại ảnh trang trước).
# Khi lỗi: mở lại đúng dòng KH đó trên Accenture, lấy lại ảnh rồi chạy lại. KHÔNG được ghi "Ảnh trùng" từ kết quả này.
import sys, os, hashlib, collections
from PIL import Image
H = collections.defaultdict(set); bad = []
for l in open(sys.argv[1], encoding='utf8'):
  if not l.strip(): continue
  c, t, p = l.rstrip('\n').split('\t')
  try:
    if os.path.getsize(p) < 5000: raise ValueError('file quá nhỏ')
    im = Image.open(p).convert('RGB'); assert min(im.size) >= 600, 'ảnh nhỏ %s' % (im.size,)
    H[hashlib.sha1(im.resize((64, 64)).tobytes()).hexdigest()].add((c, t, p))
  except Exception as e: bad.append((c, t, p, str(e)))
for v in H.values():
  if len({x[0] for x in v}) > 1: bad.append(('1 ảnh gán cho nhiều KH', sorted(v)))
for b in bad: print('LỖI', b)
print('OK' if not bad else '%d lỗi: phải lấy lại ảnh gốc' % len(bad)); sys.exit(1 if bad else 0)
