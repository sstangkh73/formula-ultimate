# รายงานปัญหา: กริดพื้นที่ทำงานมีสามคอลัมน์แต่มีลูกห้าตัว ทำให้ viewport ถูกซ่อน

ต้นฉบับภาษาอังกฤษ: `2026-11-29_323_work-area-grid-hides-viewport.md`

Status: Resolved (Work 323)

## ปัญหา

การทดสอบ Gate 5 `CAD-style shell is complete` ล้มเหลว:

```
Error: viewport
expect(locator).toBeVisible() failed
Locator:  getByTestId('viewport')
Expected: visible
Received: hidden
```

วัดใน Edge ที่ 1280×800 (สคริปต์วินิจฉัยใน `artifacts/diag/`):
`.fu-work-area` มี `grid-template-columns: 220px 780px 280px` และ
`grid-template-rows: 24px 597px`; `.fu-center-column` กว้าง 280 px สูง
24 px และ viewport ข้างในมีขนาด 280 × 0 px

## พบได้อย่างไร

ผล verify ล่าสุดของ runner (`auto-loop-workbench/.loop/last-verify.txt`, Gate 5)
และทำซ้ำได้ใน Work 323 ด้วยเซิร์ฟเวอร์ในเครื่องและสคริปต์วัดเลย์เอาต์

## เกิดขึ้นใน

`d385b34` (Work 313) ซึ่งสร้าง CAD shell โดย `ui/src/shell/Shell.tsx` ตั้ง
`gridTemplateColumns: ${browserWidth}px 1fr ${propertyWidth}px` ให้
`.fu-work-area` แต่พื้นที่นี้มีลูกห้าตัว: browser tree, splitter แนวตั้ง,
คอลัมน์กลาง, splitter แนวตั้ง, property panel

## ผลกระทบ

การจัดวางอัตโนมัติของกริดห่อลูกห้าตัวเป็นสองแถว: splitter ได้คอลัมน์ 1fr
และคอลัมน์กลาง (viewport, bottom panel, timeline) ไปอยู่ในคอลัมน์ที่สามกว้าง
280 px ในแถวที่ถูกบีบ viewport มองไม่เห็นและ property panel ย้ายไปแถวที่สอง
ผู้ใช้ทุกคนเห็นเลย์เอาต์เสียที่ 1280×800 Vitest (jsdom ไม่มีเลย์เอาต์)
จับปัญหานี้ไม่ได้

## สาเหตุราก

แม่แบบคอลัมน์ระบุสามแทร็ก แต่ splitter ถูกเพิ่มเป็นลูกของกริดโดยไม่มีแทร็กของตัวเอง

## การแก้ไข

Work 323: หนึ่งแทร็กต่อหนึ่งลูก
`${browserWidth}px 5px minmax(0, 1fr) 5px ${propertyWidth}px` วัดใน Edge
หลังแก้: พื้นที่ทำงานมีแถวเดียว (`621px`) คอลัมน์
`220px 5px 770px 5px 280px` viewport 770×377 และ Gate 5
`CAD-style shell is complete` ผ่าน

## การทดสอบถดถอย

`ui/src/shell/WorkAreaGrid.test.tsx` (2 เทสต์): จำนวนแทร็กเท่ากับจำนวนลูกที่เป็น
element และคอลัมน์กลางเป็นแทร็ก `fr` เพียงตัวเดียว (`minmax(0, 1fr)`) กับแม่แบบ
เดิมล้มทั้งสอง (`expected [ '220px', '1fr', '280px' ] to have a length of 5 but got 3`)
กับการแก้ผ่านทั้งสอง
