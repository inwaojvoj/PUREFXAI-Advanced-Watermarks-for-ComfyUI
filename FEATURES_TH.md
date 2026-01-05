# 🎉 PUREFXAI Advanced Watermarks - สรุปฟีเจอร์ทั้งหมด

## ✅ ฟีเจอร์ที่เพิ่มใหม่:

### 1. 🎬 รองรับวีดีโอ (Video Support)
- ประมวลผลแบบ batch สำหรับวีดีโอ
- รองรับทุกเฟรมของวีดีโอ
- ใช้งานร่วมกับ VHS Video nodes

### 2. 🖼️ ลายน้ำแบบโลโก้/รูปภาพ (Logo/Image Watermark)
- เพิ่มโลโก้หรือรูปภาพเป็นลายน้ำ
- รองรับ PNG, JPG, WEBP
- ปรับขนาดได้ (0.1-5.0x)
- รองรับความโปร่งใส (PNG)

### 3. 🎭 โหมดรวม (Combined Mode)
- `text` - ข้อความอย่างเดียว
- `logo` - โลโก้อย่างเดียว
- `both` - ข้อความ + โลโก้พร้อมกัน

### 4. 🎬 ลายน้ำเคลื่อนที่ (Animated/Moving Watermarks)
- **moving-horizontal** - เคลื่อนที่จากซ้ายไปขวา
- **moving-vertical** - เคลื่อนที่จากบนลงล่าง
- **moving-diagonal** - เคลื่อนที่แนวทแยง
- ปรับความเร็วได้ (0.1-10.0x)

### 5. 📍 ตำแหน่งเพิ่มเติม
- 9 ตำแหน่งคงที่ (มุม, ขอบ, กลาง)
- 3 โหมดเคลื่อนที่ (horizontal, vertical, diagonal)

## 📁 โครงสร้างโฟลเดอร์:

```
comfyui-purefxai-watermarks/
├── __init__.py                 # ไฟล์ initialization
├── purefxai_main.py           # โค้ดหลัก (รองรับวีดีโอ + โลโก้)
├── utils.py                   # ฟังก์ชันช่วยเหลือ
├── requirements.txt           # Dependencies
├── README.md                  # คู่มือฉบับเต็ม
├── pyproject.toml            # Project config
├── LICENSE                    # Apache 2.0 License
├── .gitignore                # Git ignore rules
├── example_workflow.json      # Workflow สำหรับรูปภาพ
├── example_workflow_video.json # Workflow สำหรับวีดีโอ
└── assets/
    ├── fonts/                 # โฟลเดอร์ฟอนต์
    │   └── README.md         # คำแนะนำเพิ่มฟอนต์
    └── logos/                 # โฟลเดอร์โลโก้ (ใหม่!)
        └── README.md         # คำแนะนำเพิ่มโลโก้
```

## 🎯 วิธีใช้งาน:

### สำหรับรูปภาพ:
1. Load Image → PUREFXAI Watermark → Save Image
2. เลือก watermark_type: `text`, `logo`, หรือ `both`
3. ปรับแต่งสไตล์, ตำแหน่ง, สี

### สำหรับวีดีโอ:
1. Load Video → PUREFXAI Watermark → Save Video
2. เลือก position: `moving-horizontal`, `moving-vertical`, หรือ `moving-diagonal`
3. ปรับ animation_speed สำหรับความเร็วการเคลื่อนที่

### เพิ่มโลโก้:
1. วางไฟล์ PNG โลโก้ใน `assets/logos/`
2. Restart ComfyUI
3. เลือกโลโก้จาก dropdown
4. ปรับ logo_scale ตามต้องการ

## 🎨 สไตล์ที่มี:
1. **simple** - ข้อความธรรมดา
2. **outline** - ข้อความมีขอบ
3. **shadow** - ข้อความมีเงา
4. **glow** - เรืองแสง
5. **3d** - สามมิติ
6. **neon** - นีออน

## 📊 Parameters ทั้งหมด:

| Parameter | Type | ค่าเริ่มต้น | คำอธิบาย |
|-----------|------|------------|----------|
| watermark_type | dropdown | text | ประเภท: text/logo/both |
| text | string | PUREFXAI | ข้อความลายน้ำ |
| logo_file | dropdown | none | ไฟล์โลโก้ |
| logo_scale | float | 1.0 | ขนาดโลโก้ (0.1-5.0) |
| font_name | dropdown | default | ฟอนต์ |
| font_size | int | 48 | ขนาดตัวอักษร |
| position | dropdown | bottom-right | ตำแหน่ง |
| opacity | float | 0.7 | ความโปร่งใส |
| style | dropdown | outline | สไตล์ |
| text_color | string | #FFFFFF | สีข้อความ |
| outline_color | string | #000000 | สีขอบ |
| outline_width | int | 2 | ความหนาขอบ |
| rotation | int | 0 | มุมหมุน |
| offset_x | int | 20 | ระยะแนวนอน |
| offset_y | int | 20 | ระยะแนวตั้ง |
| frame_index | int | 0 | เฟรมปัจจุบัน (สำหรับวีดีโอ) |
| animation_speed | float | 1.0 | ความเร็วเคลื่อนที่ |

## 🚀 การทดสอบ:

1. **Restart ComfyUI** - ปิดและเปิดใหม่
2. **ตรวจสอบ Console** - ดูว่ามี error หรือไม่
3. **หา Node** - Right-click → PUREFXAI → Advanced Watermark
4. **ทดสอบรูปภาพ** - ใช้ example_workflow.json
5. **ทดสอบวีดีโอ** - ใช้ example_workflow_video.json

## 💡 เคล็ดลับ:

### สำหรับวีดีโอ:
- ใช้ VHS Video nodes สำหรับโหลดและบันทึกวีดีโอ
- `frame_index` จะเพิ่มอัตโนมัติสำหรับแต่ละเฟรม
- `animation_speed` ควรอยู่ระหว่าง 1.0-3.0 สำหรับความเร็วปกติ

### สำหรับโลโก้:
- ใช้ PNG ที่มีพื้นหลังโปร่งใส
- ขนาดแนะนำ: 200x200 ถึง 500x500 pixels
- `logo_scale` 0.5-1.5 เหมาะสำหรับส่วนใหญ่

### สำหรับลายน้ำเคลื่อนที่:
- `moving-horizontal` เหมาะสำหรับวีดีโอแนวนอน
- `moving-vertical` เหมาะสำหรับวีดีโอแนวตั้ง
- ปรับ `animation_speed` ให้เหมาะกับความยาววีดีโอ

## 🔗 ลิงค์สำคัญ:

- **ดาวน์โหลดฟอนต์ฟรี**: https://www.f0nt.com/?utm_source=chatgpt.com
- **Donate (BEP20)**: 0x920deab53daf94ca2030ad5ceec2265bf5686941

## ✨ สิ่งที่เปลี่ยนแปลง:

### Version 1.0.0 (2026-01-04)
✅ รองรับวีดีโอ (batch processing)
✅ เพิ่มโหมดโลโก้/รูปภาพ
✅ ลายน้ำเคลื่อนที่ (3 โหมด)
✅ โหมดรวม (text + logo)
✅ ปรับขนาดโลโก้ได้
✅ ควบคุมความเร็วแอนิเมชัน
✅ รองรับ PNG, JPG, WEBP
✅ 6 สไตล์ข้อความ
✅ 12 ตำแหน่ง (9 คงที่ + 3 เคลื่อนที่)

---

Made with ❤️ by PUREFXAI
