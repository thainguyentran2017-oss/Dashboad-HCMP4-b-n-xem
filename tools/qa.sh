#!/bin/bash
# Kiểm tra trước mỗi lần cập nhật dashboard: lỗi script, ô NaN/undefined/% bất thường, chữ trùng màu nền (sáng + tối), tổng các bảng
SP=/tmp/claude-0/-home-claude/feaff29c-22d9-57cb-984e-c6d87f84533b/scratchpad
cd /home/claude
node $SP/chk.js sdo-de.html | tail -2
echo "--- tương phản chữ/nền (sáng)"; timeout 600 node $SP/contrast.js | cut -c1-600
echo "--- tương phản chữ/nền (tối)"; timeout 600 node $SP/contrastd.js | cut -c1-600
echo "--- ô lỗi"; timeout 900 node $SP/scan.js sdo-de.html 2>/dev/null | grep -v '"bad":\[\]' | cut -c1-300 | head -20
