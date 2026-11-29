# รายงานปัญหา: เทสต์ Codex Bridge เรียกตัวเรียก `bash` ของ WSL

ต้นฉบับภาษาอังกฤษ: `2026-11-29_308_bridge-test-resolves-wsl-bash.md`

Status: Resolved (Work 321, session ของเจ้าของ, 2026-11-29)

การแก้: เทสต์หา Git Bash จากที่อยู่ของ `git` (ไม่ใช้ตัวเรียก WSL ใน WindowsApps) และรัน `bash -n` กับ path สัมพัทธ์ด้วย `cwd=ROOT`; regression test ใหม่วาง WindowsApps ไว้หน้าสุดของ PATH ตรวจโดยมี `ui/node_modules` อยู่:
`pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` exit 0
ดู `docs/work_logs/2026-11-29_321_gate2-runner-environment-fixes-result.md`

หมายเลข: เปิดใน Work 308 ไม่มีงานของลูปใดแก้ได้ 308 จึงเป็นหมายเลขของงานที่เปิด
รายงาน ไม่ใช่ของการแก้

## ปัญหา

ในการ verify ของ runner (`auto-loop-workbench/.loop/last-verify.txt`,
2026-11-29T01:49:27 หลัง commit `8820143`) Gate 2 ล้ม:

```
FAIL: test_bridge_has_quota_exit_code (test_workbench_loop_failover.CodexBridgeTest.test_bridge_has_quota_exit_code)
AssertionError: 127 != 0 : /bin/bash: C:\Formula Ultimate\auto-loop-workbench\tools\codex.sh: No such file or directory
Ran 1240 tests in 577.455s
FAILED (failures=1, skipped=11)
```

ความล้มแบบเดียวกันพบใน verify เวลา 01:16 (บันทึกไว้ใน log ของ Work 306)
และไม่เกิดซ้ำเมื่อรัน verify จาก shell ของเอเจนต์

## พบได้อย่างไร

อ่าน `last-verify.txt` ตอนเริ่มรอบ (PROMPT ขั้นที่ 1)

## เกิดขึ้นใน

`dbb2904` (Work 307 เซสชันของเจ้าของ) ซึ่งเพิ่ม
`tests/test_workbench_loop_failover.py`

## สาเหตุหลัก

เทสต์รัน `[shutil.which("bash"), "-n", str(TOOLS / "codex.sh")]` โดยส่ง path
แบบ Windows `bash` ที่พบขึ้นกับลำดับใน `PATH`:

- shell ของเอเจนต์ (`usr/bin` ของ Git อยู่ต้น `PATH`):
  `C:\Program Files\Git\usr\bin\bash.EXE` ซึ่งรับ path แบบ Windows ได้ ผ่าน
- `PATH` ที่ไม่มีไดเรกทอรีของ Git (ตรวจด้วย
  `shutil.which("bash", path=<PATH ที่ตัดรายการ Git ออก>)`):
  `C:\Users\sstan\AppData\Local\Microsoft\WindowsApps\bash.EXE` ซึ่งเป็นตัวเรียก
  WSL `/bin/bash` ของมันเปิด `C:\...` ไม่ได้ จึงจบด้วย 127

สภาพแวดล้อมของ runner จึงน่าจะพบตัวเรียก WSL

## ผลกระทบ

- Gate 2 ล้มทุกครั้งที่ runner รัน verify ดังนั้น `verify.ps1` ไม่มีทางจบด้วย 0
  ใน runner และลูปไปถึง "เสร็จ" ด้วยตัวเองไม่ได้
- ไม่มีข้อบกพร่องของผลิตภัณฑ์: `codex.sh` ไม่มีปัญหา (`bash -n` ผ่านกับ Git Bash)

## การแก้ (ให้เจ้าของเลือก)

1. แนะนำ: ให้เทสต์เลือก Git Bash ก่อน เช่นหา `bash` จากที่ติดตั้งของ
   `shutil.which("git")` (`<Git>\usr\bin\bash.exe` หรือ `<Git>\bin\bash.exe`)
   และข้ามเมื่อมีเพียงตัวเรียกใน WindowsApps หรือส่ง path แบบ POSIX ที่สัมพัทธ์กับ
   repository พร้อม `cwd=ROOT`
2. หรือ: วาง `C:\Program Files\Git\usr\bin` ไว้ก่อน `WindowsApps` ใน `PATH` ของ
   runner (เปลี่ยนเฉพาะสภาพแวดล้อม ไม่เปลี่ยน repository)

## เทสต์กันถดถอย

ตัวเทสต์ที่แก้แล้ว เมื่อรันภายใต้ `PATH` ที่ WindowsApps มาก่อน Git
