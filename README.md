# 🎨 PUREFXAI Advanced Watermarks for ComfyUI

Professional watermarking tools for ComfyUI with text, logo, animation, and invisible watermark support.

เครื่องมือใส่ลายน้ำระดับมืออาชีพสำหรับ ComfyUI รองรับข้อความ โลโก้ แอนิเมชัน และลายน้ำมองไม่เห็น

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-Apache%202.0-green)
![ComfyUI](https://img.shields.io/badge/ComfyUI-compatible-brightgreen)

---

## 📋 Table of Contents / สารบัญ

- [Nodes](#-nodes--โหนดทั้งหมด)
- [Features](#-features--ฟีเจอร์)
- [Installation](#-installation--การติดตั้ง)
- [Usage](#-usage--วิธีใช้งาน)
- [Movement Modes](#-movement-modes--โหมดการเคลื่อนที่)
- [Blind Watermark](#-blind-watermark--ลายน้ำมองไม่เห็น)
- [Support](#-support--สนับสนุน)

---

## ✨ Nodes / โหนดทั้งหมด

### Visible Watermarks / ลายน้ำที่มองเห็นได้

| Node | Description | คำอธิบาย |
|------|-------------|----------|
| 🎨 **PUREFXAI Watermarker** | Main watermarking node | โหนดหลักสำหรับใส่ลายน้ำ |
| 📦 **PUREFXAI Batch Images** | Combine multiple images | รวมรูปหลายๆ รูปเข้าด้วยกัน |
| 🖼️ **PUREFXAI Logo Loader** | Load logo from folder | โหลดโลโก้จากโฟลเดอร์ |

### Invisible Watermarks / ลายน้ำมองไม่เห็น

| Node | Description | คำอธิบาย |
|------|-------------|----------|
| 🔒 **Blind Watermark (Encode Text)** | Hide text in image | ซ่อนข้อความในรูปภาพ |
| 🔓 **Blind Watermark (Decode Text)** | Extract hidden text | ดึงข้อความที่ซ่อนออกมา |
| 🔒 **Blind Watermark (Encode Image)** | Hide image in image | ซ่อนรูปภาพในรูปภาพ |
| 🔓 **Blind Watermark (Extract Image)** | Extract hidden image | ดึงรูปภาพที่ซ่อนออกมา |

---

## 🎭 Features / ฟีเจอร์

### Text Styles / สไตล์ข้อความ (6 แบบ)

| Style | English | ไทย |
|-------|---------|-----|
| **simple** | Clean text | ข้อความธรรมดา |
| **outline** | Text with border | ข้อความมีขอบ |
| **shadow** | Drop shadow | เงาตกกระทบ |
| **glow** | Soft glow | เรืองแสงนุ่ม |
| **3d** | 3D depth effect | เอฟเฟกต์ 3 มิติ |
| **neon** | Neon glow | แสงนีออน |

### Movement Modes / โหมดการเคลื่อนที่ (10 แบบ)

| Mode | English | ไทย | Visual |
|------|---------|-----|--------|
| **horizontal** | Left to right | ซ้ายไปขวา | → → → |
| **vertical** | Top to bottom | บนลงล่าง | ↓ ↓ ↓ |
| **diagonal** | Diagonal | แนวทแยง | ↘ ↘ ↘ |
| **bounce** | Horizontal bounce | เด้งแนวนอน | ← → ← |
| **bounce_2d** | DVD style bounce | เด้งแบบ DVD | ↖ ↗ ↙ ↘ |
| **random** | Random position | ตำแหน่งสุ่ม | ? ? ? |
| **spiral** | Spiral from center | วงก้นหอย | 🌀 |
| **zigzag** | Zigzag pattern | ซิกแซก | ⚡ |
| **wave** | Sine wave | คลื่นไซน์ | 🌊 |
| **shake** | Vibration | สั่นสะเทือน | 📳 |

---

## 📦 Installation / การติดตั้ง

### Method 1: ComfyUI Manager (Recommended / แนะนำ)

1. Open ComfyUI Manager / เปิด ComfyUI Manager
2. Search "PUREFXAI Watermarks" / ค้นหา "PUREFXAI Watermarks"
3. Click Install / คลิกติดตั้ง
4. Restart ComfyUI / รีสตาร์ท ComfyUI

### Method 2: Manual / ติดตั้งเอง

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/purefxai/comfyui-purefxai-watermarks.git
```

---

## 🎯 Usage / วิธีใช้งาน

### Basic Image Watermark / ใส่ลายน้ำรูปภาพพื้นฐาน

```
LoadImage → PUREFXAI Watermarker → SaveImage
```

**Steps / ขั้นตอน:**
1. Add **LoadImage** node / เพิ่มโหนด LoadImage
2. Add **PUREFXAI Watermarker** node / เพิ่มโหนด PUREFXAI Watermarker
3. Connect IMAGE output to input / ต่อ output IMAGE เข้า input
4. Set text and style / ตั้งค่าข้อความและสไตล์
5. Add **SaveImage** node / เพิ่มโหนด SaveImage

### With Logo / ใส่โลโก้

```
LoadImage ──────┬──→ PUREFXAI Watermarker → SaveImage
                │
Logo Loader ────┘
```

**Steps / ขั้นตอน:**
1. Put logo file in `assets/logos/` / วางไฟล์โลโก้ใน `assets/logos/`
2. Restart ComfyUI / รีสตาร์ท ComfyUI
3. Add **Logo Loader** node / เพิ่มโหนด Logo Loader
4. Connect to **logo_image** input / ต่อเข้า input logo_image

### Video with Moving Watermark / วีดีโอกับลายน้ำเคลื่อนที่

```
VHS_LoadVideo → PUREFXAI Watermarker → VHS_VideoCombine
                 (move_watermark: ON)
```

**Steps / ขั้นตอน:**
1. Install **VideoHelperSuite** (VHS) / ติดตั้ง VideoHelperSuite
2. Enable `move_watermark = True` / เปิด move_watermark
3. Set `move_direction` / เลือกทิศทางการเคลื่อนที่
4. Adjust `move_watermark_step` for speed / ปรับความเร็ว

---

## 🎬 Movement Modes / โหมดการเคลื่อนที่

### bounce_2d (DVD Style / แบบ DVD)

The watermark bounces around the screen like a DVD screensaver logo, never going off-screen.

ลายน้ำจะเด้งไปมารอบจอเหมือนโลโก้ DVD screensaver ไม่หลุดออกจากจอ

```
Settings / ตั้งค่า:
- move_watermark: True
- move_watermark_step: 3-5 (slow/ช้า) or 10+ (fast/เร็ว)
- move_direction: bounce_2d
```

### random (Random Position / ตำแหน่งสุ่ม)

Each frame shows the watermark at a different random position. Great for preventing cropping.

แต่ละเฟรมจะแสดงลายน้ำที่ตำแหน่งสุ่มต่างกัน เหมาะสำหรับป้องกันการ crop

```
Settings / ตั้งค่า:
- move_watermark: True
- move_direction: random
```

### spiral (Spiral Pattern / วงก้นหอย)

The watermark spirals outward from the center.

ลายน้ำจะหมุนเป็นวงก้นหอยออกจากกลาง

### wave (Wave Motion / เคลื่อนที่แบบคลื่น)

Smooth sine wave movement, great for calm/water effects.

เคลื่อนที่แบบคลื่นไซน์ เหมาะกับเอฟเฟกต์น้ำหรือความสงบ

### shake (Vibration / สั่นสะเทือน)

Small random vibrations around the position. Use for alerts or excitement.

สั่นสะเทือนเล็กน้อยรอบตำแหน่ง ใช้สำหรับแจ้งเตือนหรือความตื่นเต้น

---

## 🔒 Blind Watermark / ลายน้ำมองไม่เห็น

### What is Blind Watermark? / ลายน้ำมองไม่เห็นคืออะไร?

**English:**
Blind watermark embeds invisible text or images into your artwork. The watermark cannot be seen by human eyes but can be extracted later using the decode node. Great for copyright protection.

**ไทย:**
ลายน้ำมองไม่เห็นคือการซ่อนข้อความหรือรูปภาพไว้ในผลงานของคุณ ลายน้ำนี้มองไม่เห็นด้วยตาเปล่า แต่สามารถดึงออกมาได้ภายหลังด้วยโหนด decode เหมาะสำหรับปกป้องลิขสิทธิ์

### Encoding Text / ซ่อนข้อความ

```
LoadImage → Blind Watermark (Encode Text) → SaveImage
             ↓
          Enter secret text / ใส่ข้อความลับ
```

**Parameters / พารามิเตอร์:**
- `watermark_text`: Your secret text / ข้อความลับของคุณ
- `strength`: 1.0 (default) - Higher = more robust but visible artifacts / สูงกว่า = ทนทานกว่าแต่อาจเห็นรอย
- `block_size`: 4 (default) - Must remember for decoding! / ต้องจำไว้สำหรับ decode!

### Decoding Text / ดึงข้อความออกมา

```
LoadImage (watermarked) → Blind Watermark (Decode Text) → ShowText
                          ↓
                       Use same block_size! / ใช้ block_size เดิม!
```

### ⚠️ Important Notes / ข้อควรระวัง

**English:**
- Remember `block_size` used during encoding
- Resizing or heavy compression may destroy the watermark
- Works best with PNG format

**ไทย:**
- จำค่า `block_size` ที่ใช้ตอน encode ไว้
- การ resize หรือ compress มากๆ อาจทำให้ลายน้ำหายได้
- ทำงานได้ดีที่สุดกับไฟล์ PNG

---

## 🔤 Adding Fonts / เพิ่มฟอนต์

### Steps / ขั้นตอน:

1. **Download fonts / ดาวน์โหลดฟอนต์:**
   - Free fonts: [F0NT.com](https://www.f0nt.com/)
   - ฟอนต์ฟรี: [F0NT.com](https://www.f0nt.com/)

2. **Copy to folder / คัดลอกไปยังโฟลเดอร์:**
   ```
   custom_nodes/comfyui-purefxai-watermarks/assets/fonts/
   ```

3. **Restart ComfyUI / รีสตาร์ท ComfyUI**

4. **Select from dropdown / เลือกจาก dropdown**

### Supported formats / รูปแบบที่รองรับ:
- `.ttf` (TrueType Font)
- `.otf` (OpenType Font)

---

## 🖼️ Adding Logos / เพิ่มโลโก้

### Steps / ขั้นตอน:

1. **Prepare logo / เตรียมโลโก้:**
   - PNG with transparency recommended / แนะนำ PNG ที่มีพื้นหลังโปร่งใส
   - Size: 200-500px / ขนาด: 200-500 พิกเซล

2. **Copy to folder / คัดลอกไปยังโฟลเดอร์:**
   ```
   custom_nodes/comfyui-purefxai-watermarks/assets/logos/
   ```

3. **Restart ComfyUI / รีสตาร์ท ComfyUI**

4. **Use Logo Loader node or select from dropdown / ใช้โหนด Logo Loader หรือเลือกจาก dropdown**

---

## ⚙️ Parameters Reference / ตารางพารามิเตอร์

### PUREFXAI Watermarker

| Parameter | Type | Default | Description | คำอธิบาย |
|-----------|------|---------|-------------|----------|
| watermark_text | STRING | PUREFXAI | Watermark text | ข้อความลายน้ำ |
| font | DROPDOWN | default | Font selection | เลือกฟอนต์ |
| font_size | INT | 48 | Text size (8-500) | ขนาดตัวอักษร |
| text_color | STRING | #FFFFFF | Text color (hex) | สีข้อความ |
| text_opacity | FLOAT | 0.8 | Text transparency | ความโปร่งใสข้อความ |
| text_style | DROPDOWN | outline | Visual style | สไตล์ |
| outline_color | STRING | #000000 | Outline color | สีขอบ |
| outline_width | INT | 2 | Outline thickness | ความหนาขอบ |
| logo_scale_percentage | INT | 100 | Logo size % | ขนาดโลโก้ % |
| logo_opacity | FLOAT | 0.8 | Logo transparency | ความโปร่งใสโลโก้ |
| x_position | DROPDOWN | right | Horizontal position | ตำแหน่งแนวนอน |
| y_position | DROPDOWN | bottom | Vertical position | ตำแหน่งแนวตั้ง |
| x_padding | INT | 20 | Horizontal offset | ระยะห่างแนวนอน |
| y_padding | INT | 20 | Vertical offset | ระยะห่างแนวตั้ง |
| rotation | INT | 0 | Rotation angle | มุมหมุน |
| move_watermark | BOOLEAN | False | Enable movement | เปิดการเคลื่อนที่ |
| move_watermark_step | INT | 10 | Movement speed | ความเร็ว |
| move_direction | DROPDOWN | horizontal | Movement direction | ทิศทาง |

---

## 📋 Example Workflows / ตัวอย่าง Workflow

Included in the installation / รวมอยู่ในการติดตั้ง:

| File | Description | คำอธิบาย |
|------|-------------|----------|
| `example_workflow.json` | Basic image watermark | ลายน้ำรูปภาพพื้นฐาน |
| `example_workflow_video.json` | Video with moving watermark | วีดีโอกับลายน้ำเคลื่อนที่ |
| `example_workflow_blind.json` | Invisible watermark | ลายน้ำมองไม่เห็น |

---

## 🐛 Troubleshooting / แก้ไขปัญหา

### Node not appearing / โหนดไม่แสดง

**English:**
1. Restart ComfyUI completely
2. Check console for errors
3. Verify files in custom_nodes folder

**ไทย:**
1. รีสตาร์ท ComfyUI ใหม่ทั้งหมด
2. ตรวจสอบ console ว่ามี error หรือไม่
3. ตรวจสอบไฟล์ในโฟลเดอร์ custom_nodes

### Font not loading / ฟอนต์ไม่โหลด

**English:**
1. Ensure font is `.ttf` or `.otf` format
2. Check file permissions
3. Restart ComfyUI after adding fonts

**ไทย:**
1. ตรวจสอบว่าฟอนต์เป็นไฟล์ `.ttf` หรือ `.otf`
2. ตรวจสอบสิทธิ์การเข้าถึงไฟล์
3. รีสตาร์ท ComfyUI หลังเพิ่มฟอนต์

### Blind watermark not extracting / ดึงลายน้ำมองไม่เห็นไม่ได้

**English:**
1. Use the same `block_size` as encoding
2. Image may have been modified/compressed
3. Try adjusting `threshold` parameter

**ไทย:**
1. ใช้ค่า `block_size` เดิมกับตอน encode
2. รูปอาจถูกแก้ไขหรือ compress
3. ลองปรับค่า `threshold`

---

## 💝 Support / สนับสนุน

If you find this node useful, please consider supporting development!
หากคุณพบว่าโหนดนี้มีประโยชน์ กรุณาพิจารณาสนับสนุนการพัฒนา!

### 💰 Donate / บริจาค

**BEP20 (BSC):** `0x920deab53daf94ca2030ad5ceec2265bf5686941`

### 🔗 Contact / ติดต่อ

- **Facebook:** [PUREFXAI](https://www.facebook.com/pureasiart)
- **Free Fonts / ฟอนต์ฟรี:** [F0NT.com](https://www.f0nt.com/)

---

## 📄 License / ลิขสิทธิ์

Apache License 2.0

---

## 📝 Changelog / บันทึกการเปลี่ยนแปลง

### v1.0.0 (2026-01-04)

**English:**
- ✨ Initial release
- 🎨 6 text styles
- 🎬 10 movement modes (including bounce_2d, random, spiral, wave)
- 🔒 Blind watermark (invisible)
- 🖼️ Logo watermarks
- 📦 Batch processing
- 🔤 Custom fonts support

**ไทย:**
- ✨ เปิดตัวเวอร์ชันแรก
- 🎨 สไตล์ข้อความ 6 แบบ
- 🎬 โหมดการเคลื่อนที่ 10 แบบ (รวม bounce_2d, random, spiral, wave)
- 🔒 ลายน้ำมองไม่เห็น
- 🖼️ ลายน้ำโลโก้
- 📦 ประมวลผลแบบ batch
- 🔤 รองรับฟอนต์กำหนดเอง

---

Made with ❤️ by PUREFXAI

[Facebook](https://www.facebook.com/pureasiart) | [Free Fonts](https://www.f0nt.com/)