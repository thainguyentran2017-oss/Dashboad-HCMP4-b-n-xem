# Bản xem → GitHub Pages không bị kẹt bộ nhớ đệm: index.html = trang tải nhỏ, luôn lấy app.html mới nhất (?v=thời gian), file data/*.js gắn ?v=
import time, subprocess, sys
R='/home/claude/dashboad-hcmp4-b-n-xem'; ST=str(int(time.time()))
s=open('/home/claude/sdo-de-share.html',encoding='utf8').read()
a='t.src = src;'; assert s.count(a)==1; s=s.replace(a,'t.src = src + "?v=%s";'%ST)
open(R+'/app.html','w',encoding='utf8').write(s)
L='''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Cache-Control" content="no-cache"><title>Dashboard HCMP4 Bản xem</title>
<style>body{margin:0;font:16px system-ui,sans-serif;background:#f5f8fd;color:#0f172a}#ld{padding:40px 20px;text-align:center}</style></head><body><div id="ld">Đang tải dữ liệu mới nhất…</div>
<script>
(function(){var u='app.html?v='+Date.now();
fetch(u,{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.text();}).then(function(h){document.open();document.write(h);document.close();}).catch(function(){location.replace(u);});})();
</script></body></html>'''
open(R+'/index.html','w',encoding='utf8').write(L)
msg=sys.argv[1] if len(sys.argv)>1 else 'Cập nhật bản xem'
msg+='\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YY3rUvmnu2GYivuSPTrWJf'
subprocess.run(['git','add','index.html','app.html'],cwd=R,check=True)
subprocess.run(['git','commit','-qm',msg],cwd=R)
p=subprocess.run(['git','push','-q'],cwd=R,capture_output=True,text=True); print('push',p.returncode,p.stderr[-200:])
