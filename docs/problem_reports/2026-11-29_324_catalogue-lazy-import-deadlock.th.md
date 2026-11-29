# รายงานปัญหา 324: คำขอแค็ตตาล็อกพร้อมกันทำให้ lazy import ของฟิสิกส์ deadlock

ต้นฉบับภาษาอังกฤษ: `2026-11-29_324_catalogue-lazy-import-deadlock.md`

Status: Resolved (fixed in Work 324)

## Problem

เมื่อ `/api/circuits` และ `/api/corridors` เป็นคำขอแรกของโปรเซส workbench
ที่เพิ่งเริ่ม และมาถึงพร้อมกัน คำขอหนึ่งจะล้มด้วย HTTP 500 log เซิร์ฟเวอร์แสดง:

```
_frozen_importlib._DeadlockError: deadlock detected by _ModuleLock('formula_ultimate.physics.corridor')
KeyError: 'formula_ultimate.physics'
```

## How it was found

เห็นใน log เซิร์ฟเวอร์ของ Gate 5 ระหว่าง Work 323 ทำซ้ำได้โดยไม่ต้องมี FastAPI
ด้วย `artifacts/repro324.py`: 8 เธรดหลัง barrier เรียก `list_circuits` และ
`list_corridors` ในอินเทอร์พรีเตอร์ใหม่ รัน 3 ครั้งจาก 3 ครั้งพิมพ์ error
ทั้งสองข้างบน

## Introduced in

`2f6e852` (Work 305) ซึ่งเพิ่ม `src/formula_ultimate/workbench/catalogues.py`
พร้อม import ระดับฟังก์ชันของ `formula_ultimate.physics.circuit` และ
`formula_ultimate.physics.corridor`

## Impact

การโหลดหน้าแรกของ UI ส่งคำขอแค็ตตาล็อกทั้งสองพร้อมกัน ตัวเรียกดู Circuits หรือ
viewport ของ corridor จึงอาจว่างเปล่าบนเซิร์ฟเวอร์ที่เพิ่งเริ่ม การลองใหม่สำเร็จ
เมื่อ import เสร็จแล้ว ไม่มีผลลัพธ์ฟิสิกส์ใดผิด

## Root cause

FastAPI รัน endpoint แบบ sync ใน thread pool เธรด A import
`formula_ultimate.physics.circuit` ซึ่งรัน `formula_ultimate/physics/__init__.py`
ก่อน ไฟล์นั้น import `.circuit` แล้วตามด้วย `.corridor` ขณะเดียวกันเธรด B import
`formula_ultimate.physics.corridor` โดยตรง แต่ละเธรดถือ module lock หนึ่งตัวและรอ
อีกตัว importlib จึงยก `_DeadlockError` แล้วแพ็กเกจที่ initialise ไม่ครบจะถูกลบ
ออกจาก `sys.modules` ทำให้เกิด `KeyError` ในอีกเธรด

## Fix

import โมดูลฟิสิกส์ครั้งเดียวตอนโหลดโมดูล `catalogues.py` แทนการ import
ในฟังก์ชัน การโหลดโมดูลเกิดในเธรดหลักตอนสร้าง app ก่อนมีเธรดของคำขอใด ๆ

## Regression test

`tests/test_workbench_catalogue_concurrency.py` เปิดอินเทอร์พรีเตอร์ใหม่
(subprocess) ที่เรียก `list_circuits` และ `list_corridors` จาก 8 เธรดหลัง
barrier และล้มถ้ามีเธรดใดยก exception
