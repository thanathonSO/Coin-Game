# Orbit Coins

<p align="center">
  <img src="images/alien.png" height="72" alt="ยานเอเลี่ยน">
  <img src="images/coins.png" height="48" alt="เหรียญทอง">
  <img src="images/bonus_coin.png" height="48" alt="เหรียญโบนัส">
  <img src="images/rainbow_coin.png" height="48" alt="เหรียญสายรุ้ง">
  <img src="images/fake_coin.png" height="48" alt="เหรียญปลอม">
</p>
<p align="center">
  <a href="https://www.python.org/"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/python/python-original.svg" height="56" alt="Python"></a>
  &nbsp;&nbsp;&nbsp;
  <a href="https://www.pygame.org/"><img src="https://www.pygame.org/docs/_static/pygame_logo.png" height="56" alt="pygame"></a>
</p>

บังคับยานรับเหรียญทองและหลบเหรียญปลอม ยิ่งเก็บได้ต่อเนื่อง คะแนนยิ่งคูณ พอขึ้นเลเวลจะเจอเหรียญโบนัส พายุเหรียญปลอม และคลื่นดาวตก เกมเขียนด้วย Python และ Pygame Zero

## สารบัญ

- [ตัวอย่างเกม](#ตัวอย่างเกม)
- [เปิดเกม](#เปิดเกม)
- [วิธีเล่น](#วิธีเล่น)
  - [ปุ่มควบคุม](#ปุ่มควบคุม)
  - [เหรียญและชีวิต](#เหรียญและชีวิต)
  - [คอมโบและคะแนน](#คอมโบและคะแนน)
  - [คะแนนพิเศษ](#คะแนนพิเศษ)
  - [การได้ชีวิตคืน](#การได้ชีวิตคืน)
  - [เลเวล](#เลเวล)
- [เหตุการณ์พิเศษ](#เหตุการณ์พิเศษ)
- [ภาพในเกม](#ภาพในเกม)
- [หน้าจอและสถิติ](#หน้าจอและสถิติ)
  - [สถานะของหน้าจอ](#สถานะของหน้าจอ)
  - [ค่าที่ผู้เล่นเห็น](#ค่าที่ผู้เล่นเห็น)
- [โครงสร้างโค้ด](#โครงสร้างโค้ด)
  - [กติกาและการเคลื่อนที่](#กติกาและการเคลื่อนที่)
  - [ภาพและเอฟเฟกต์](#ภาพและเอฟเฟกต์)
  - [หน้าจอและงานสนับสนุน](#หน้าจอและงานสนับสนุน)
  - [ตรวจโค้ด](#ตรวจโค้ด)
  - [วัดเวลาในเกม](#วัดเวลาในเกม)
  - [สร้างไฟล์เล่นเกมสำหรับ Windows](#สร้างไฟล์เล่นเกมสำหรับ-windows)
  - [ทำเอฟเฟกต์ด้วย Effekseer](#ทำเอฟเฟกต์ด้วย-effekseer)

## ตัวอย่างเกม

<p align="center">
  <img src="docs/screenshots/gameplay.gif" width="512" alt="ตัวอย่างการเล่น Orbit Coins ช่วงเก็บเหรียญ Frenzy และ Comet Sweep">
</p>

## เปิดเกม

ใช้ **Python 3.13** ถ้ายังไม่มี ให้ดาวน์โหลดจาก [python.org](https://www.python.org/downloads/) หรือใช้ `winget install Python.Python.3.13` บน Windows

เปิด PowerShell ในโฟลเดอร์ที่มีไฟล์ `my_game.py` ติดตั้งไลบรารีครั้งแรกด้วยคำสั่งนี้

```powershell
py -3.13 -m pip install -r requirements.txt
```

จากนั้นใช้คำสั่งนี้ทุกครั้งที่เปิดเกม

```powershell
py -3.13 my_game.py
```

บน Windows ใช้ `py --list` เช็กรุ่นที่ติดตั้ง ส่วน macOS และ Linux ใช้ `python3.13` แทน `py -3.13` ในคำสั่งด้านบน

เกมเลือกความละเอียดให้ตามขนาดจอ ถ้าอยากกำหนดเอง ให้ตั้ง `$env:ORBIT_RENDER_SCALE = '2'` ใน PowerShell ก่อนเปิดเกม ใช้ค่าได้ตั้งแต่ `1` ถึง `3`

[กลับไปสารบัญ](#สารบัญ)

## วิธีเล่น

กด **Play** เพื่อเริ่มรอบ ยานเริ่มด้วย 5 ชีวิต รับเหรียญทองเพื่อทำคะแนนและขึ้นเลเวล พลาดเหรียญทองแต่ละครั้งเสีย 1 ชีวิต พอชีวิตหมด เกมจะขึ้นหน้าสรุปคะแนน

### ปุ่มควบคุม

| ปุ่ม | การควบคุม |
| --- | --- |
| `←` `→` หรือ `A` `D` | เลื่อนยาน |
| `Esc` | พักเกมหรือเล่นต่อ กดที่หน้าสรุปเพื่อกลับเมนู |
| `M` | เปิดหรือปิดเสียง |
| `F11` หรือ `Alt` + `Enter` | สลับระหว่างเต็มจอกับหน้าต่าง โหมดหน้าต่างลากขอบเพื่อปรับขนาดได้ |
| `↑` `↓` หรือ `Tab` | เลื่อนเลือกปุ่มในเมนู |
| `Enter` `Space` หรือคลิกซ้าย | กดปุ่มในเมนู |

### เหรียญและชีวิต

| สิ่งที่ตกลงมา | เมื่อโดนยาน | เมื่อตกพื้น |
| --- | --- | --- |
| <img src="images/coins.png" width="24" alt=""> **เหรียญทอง** | ได้ 1 คะแนน และนับเพิ่ม 1 เหรียญสำหรับขึ้นเลเวล | เสีย 1 ชีวิต คอมโบลดลง 1 ขั้น |
| <img src="images/fake_coin.png" width="24" alt=""> **เหรียญปลอม** | เสีย 1 คะแนน คอมโบกลับเป็น ×1 | ไม่มีผล |
| <img src="images/bonus_coin.png" width="24" alt=""> **เหรียญโบนัส** · เลเวล 4 ขึ้นไป | ได้ 3 คะแนน | ไม่มีผล |
| <img src="images/rainbow_coin.png" width="24" alt=""> **เหรียญสายรุ้ง** · เลเวล 7 ขึ้นไป | ได้ 10 คะแนน และเริ่ม [Frenzy](#เหตุการณ์พิเศษ) | ไม่มีผล |

คะแนนที่ได้รับในตารางเป็นคะแนนก่อนคูณ การชนเหรียญปลอมหักครั้งละ 1 คะแนน

### คอมโบและคะแนน

คอมโบเพิ่มเมื่อเก็บเหรียญทอง โบนัส หรือสายรุ้งต่อเนื่องกัน ยิ่งเก็บติดกันมาก ตัวคูณคะแนนยิ่งสูง

| เหรียญที่รับติดกัน | 0–2 | 3–5 | 6–9 | 10–14 | 15 ขึ้นไป |
| --- | ---: | ---: | ---: | ---: | ---: |
| ตัวคูณ | ×1 | ×2 | ×3 | ×4 | ×5 |

ตัวคูณใหม่เริ่มใช้กับเหรียญที่เก็บถึงเกณฑ์ทันที เช่น เหรียญทองใบที่ 3 ในคอมโบจะได้ 2 คะแนนในช่วงปกติ พลาดเหรียญทองจาก ×3 จะลดเหลือ ×2

### คะแนนพิเศษ

- **Perfect** รับเหรียญทองตรงกลางยาน ได้ 2 คะแนนก่อนคูณ
- **Close Call** รับเหรียญทองตอนที่มีเหรียญปลอมอยู่เหนือยานใกล้ ๆ ได้เพิ่ม 3 คะแนนก่อนคูณ

วิธีคิดคือเอาคะแนนเหรียญรวมกับแต้ม Close Call แล้วคูณด้วยคอมโบและตัวคูณช่วงพิเศษ เช่น รับแบบ Perfect ตอนคอมโบ ×2 และ Frenzy ×2 จะได้ `2 × 2 × 2 = 8 คะแนน`

ถ้า Frenzy กับ Decoy Storm เกิดพร้อมกัน เกมใช้ตัวคูณช่วงพิเศษ ×3

### การได้ชีวิตคืน

ได้ชีวิตคืน 1 ดวงเมื่อขึ้นเลเวลหรือเก็บเหรียญติดกันครบ 10 เหรียญ สูงสุด 5 ชีวิต การพลาดเหรียญทองหรือชนเหรียญปลอมจะเริ่มนับสตรีค 10 เหรียญใหม่

### เลเวล

เลเวลขึ้นตาม **จำนวนเหรียญทองที่เก็บได้ในรอบนั้น** ดูความคืบหน้าได้ที่แถบใต้คำว่า **Level** ตัวอย่างเช่น เก็บทองครบ 6 เหรียญจะขึ้นเลเวล 2 จากนั้นเก็บเพิ่มอีก 7 เหรียญ รวมเป็น 13 เหรียญ จะขึ้นเลเวล 3

| ขึ้นเลเวล | ทองที่ต้องเก็บเพิ่มจากเลเวลก่อน | ทองที่เก็บได้รวมในรอบ | สิ่งที่เจอ |
| ---: | ---: | ---: | --- |
| 1 | — | 0 | เริ่มเกม มีเหรียญปลอม 1 เหรียญ |
| 2 | 6 | 6 | เหรียญตกเร็วขึ้น |
| 3 | 7 | 13 | เหรียญปลอมเพิ่มเป็น 2 เหรียญ |
| 4 | 8 | 21 | เริ่มมีเหรียญโบนัส |
| 5 | 9 | 30 | Bonus Rush ครั้งแรก |
| 6 | 10 | 40 | เหรียญปลอมเพิ่มเป็น 3 เหรียญ เริ่มเจอ Decoy Storm และ Comet Sweep |
| 7 | 11 | 51 | เหรียญปลอมเพิ่มเป็น 4 เหรียญ เริ่มมีเหรียญสายรุ้ง |

หลังเลเวล 7 ยังขึ้นเลเวลต่อได้ โดยจำนวนทองที่ต้องเก็บเพิ่มจะมากขึ้นทีละ 1 เหรียญ ส่วนความเร็วตกพื้นฐานเพิ่มจนถึงเลเวล 15

## เหตุการณ์พิเศษ

| เหตุการณ์ | ลักษณะ | ระยะเวลา | โบนัสพื้นฐานเมื่อรอด |
| --- | --- | --- | ---: |
| <img src="docs/icons/decoy-storm.png" width="30" alt=""> **[Decoy Storm](docs/screenshots/storm.png)** | เหรียญปลอมตกถี่และเร็วขึ้น คะแนนจากการรับเหรียญ ×3 | 6 วินาที | 15 คะแนน |
| <img src="docs/icons/comet-sweep.png" width="30" alt=""> **[Comet Sweep](docs/screenshots/sweep.png)** | ดาวตกสีแดงกวาดลงมาเป็นแถว ให้หลบผ่านช่องว่าง ชนดาวตกเสียคะแนนและคอมโบเหมือนชนเหรียญปลอม | 6.5 วินาที | 25 คะแนน |
| <img src="docs/icons/bonus-rush.png" width="30" alt=""> **[Bonus Rush](docs/screenshots/rush.png)** | เจอทุก 5 เลเวล เช่น 5, 10 และ 15 เหรียญตกช้าลง เหรียญโบนัสออกบ่อยขึ้น พลาดทองแล้วยังมีชีวิตเท่าเดิม คอมโบลดตามปกติ | ตลอดเลเวล | — |
| <img src="docs/icons/frenzy.png" width="30" alt=""> **[Frenzy](docs/screenshots/frenzy.png)** | เริ่มเมื่อรับเหรียญสายรุ้ง เหรียญที่เก็บต่อจากนั้นได้คะแนน ×2 เป็นตัวเลขสีรุ้ง | 5 วินาที | — |

ตั้งแต่เลเวล 6 เกมจะสลับ **Decoy Storm** กับ **Comet Sweep** โดยมีคำเตือนก่อนเริ่ม ช่วง Bonus Rush จะพักการเริ่มเหตุการณ์สองแบบนี้

โบนัสในตารางได้จากการหลบเหรียญปลอมหรือดาวตกของเหตุการณ์ให้ครบช่วง เกมคูณโบนัสตามคอมโบและ Frenzy ที่ยังทำงานตอนจบเหตุการณ์

[กลับไปสารบัญ](#สารบัญ)

## ภาพในเกม

| เมนูหลัก | เล่นและสะสมคอมโบ |
| --- | --- |
| ![เมนูหลัก Orbit Coins](docs/screenshots/menu.png) | ![เก็บเหรียญและสะสมคอมโบ](docs/screenshots/play.png) |

| Comet Sweep | Frenzy |
| --- | --- |
| ![คลื่นดาวตกสีแดงและเหรียญทอง](docs/screenshots/sweep.png) | ![คะแนนสีรุ้งระหว่าง Frenzy](docs/screenshots/frenzy.png) |

| พักเกม | สรุปผล |
| --- | --- |
| ![หน้าพักเกม](docs/screenshots/pause.png) | ![คะแนนและสถิติหลังจบรอบ](docs/screenshots/results.png) |

[ภาพ Bonus Rush](docs/screenshots/rush.png) · [ภาพคำเตือน](docs/screenshots/warning.png) · [ภาพ Decoy Storm](docs/screenshots/storm.png) · [ภาพทั้งหมด](docs/screenshots/)

## หน้าจอและสถิติ

### สถานะของหน้าจอ

| หน้าจอ | การใช้งาน |
| --- | --- |
| `HOME` | เลือก Play เพื่อเริ่มรอบ หรือ Quit เพื่อออก |
| `PLAYING` | เก็บเหรียญจนชีวิตหมด กด `Esc` เพื่อพัก |
| `PAUSED` | Resume เล่นต่อ หรือ Main menu เพื่อกลับหน้าแรก |
| `RESULTS` | ดูสถิติหลังจบรอบ เลือก Play again หรือ Main menu |

### ค่าที่ผู้เล่นเห็น

| ค่า | ความหมาย |
| --- | --- |
| Score | คะแนนของรอบนี้ ติดลบได้เมื่อชนเหรียญปลอม |
| Best score | คะแนนสูงสุดที่เคยทำได้ |
| Lives | ชีวิตที่เหลือ |
| Level | เลเวลปัจจุบัน แถบด้านล่างแสดงความคืบหน้าไปเลเวลถัดไป |
| Combo | ตัวคูณที่ใช้อยู่ ตั้งแต่ ×1 ถึง ×5 |
| <img src="images/result_gold.png" width="22" alt=""> Gold | จำนวนเหรียญทองที่รับในรอบนี้ |
| <img src="images/result_perfect.png" width="22" alt=""> Perfect | จำนวนครั้งที่รับเหรียญทองตรงกลางยาน |
| <img src="images/result_combo.png" width="22" alt=""> Best combo | จำนวนเหรียญที่รับติดกันสูงสุดในรอบนี้ |

เกมบันทึกคะแนนสูงสุดเมื่อจบรอบลง `best_score.json` ลบไฟล์นี้ได้เมื่อต้องการเริ่มนับใหม่

[กลับไปสารบัญ](#สารบัญ)

## โครงสร้างโค้ด

| ส่วน | หน้าที่ |
| --- | --- |
| [`my_game.py`](my_game.py) | เปิดหน้าต่างเกมและรับอินพุต |
| [`orbit_coins/core/`](orbit_coins/core/) | กติกา คะแนน การเคลื่อนที่ และเหตุการณ์ |
| [`orbit_coins/graphics/`](orbit_coins/graphics/) | ภาพ แอนิเมชัน ไอคอน และเอฟเฟกต์ |
| [`orbit_coins/screens/`](orbit_coins/screens/) | เมนู พักเกม และสรุปผล |
| [`orbit_coins/services/`](orbit_coins/services/) | เสียง หน้าต่าง ฟอนต์ และบันทึกสถิติ |
| [`tests/`](tests/) | ตรวจวิธีคิดคะแนน เหตุการณ์พิเศษ และการเล่นตั้งแต่เริ่มจนจบรอบ |

### กติกาและการเคลื่อนที่

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`config.py`](orbit_coins/config.py) | ขนาดสนาม ขอบพื้น และตำแหน่งเลน |
| [`game.py`](orbit_coins/core/game.py) | การชน การให้คะแนน ชีวิต และลำดับการเล่นหนึ่งรอบ |
| [`levels.py`](orbit_coins/core/levels.py) | เกณฑ์เลเวล แรงโน้มถ่วง และจำนวนเหรียญปลอม |
| [`player.py`](orbit_coins/core/player.py) | ความเร็วและการเบรกของยาน |
| [`coin.py`](orbit_coins/core/coin.py) | จังหวะปล่อยและเส้นทางของเหรียญ |
| [`falling.py`](orbit_coins/core/falling.py) | เลือกเลนและเวลาปล่อยเหรียญปกติ |
| [`combo.py`](orbit_coins/core/combo.py) | เกณฑ์ตัวคูณและสถิติคอมโบ |
| [`round_state.py`](orbit_coins/core/round_state.py) | คะแนน ชีวิต สถิติ และตัวจับเวลา |
| [`events.py`](orbit_coins/core/events.py) | ข้อมูลเหตุการณ์ที่ใช้แสดงผล |
| [`hazards.py`](orbit_coins/core/hazards.py) | ลำดับช่วงพัก คำเตือน และเหตุการณ์ |
| [`spawner.py`](orbit_coins/core/spawner.py) | ปล่อยเหรียญปลอมและจัดแถวดาวตก |

### ภาพและเอฟเฟกต์

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`playfield.py`](orbit_coins/graphics/playfield.py) · [`sky.py`](orbit_coins/graphics/sky.py) | ประกอบเฟรมเกมและเปลี่ยนบรรยากาศตามเลเวล |
| [`ship.py`](orbit_coins/graphics/ship.py) · [`thruster.py`](orbit_coins/graphics/thruster.py) · [`alien_face.py`](orbit_coins/graphics/alien_face.py) · [`ship_breakup.py`](orbit_coins/graphics/ship_breakup.py) | ยาน เปลวเครื่องยนต์ สีหน้า และแอนิเมชันก่อนขึ้นหน้าสรุป |
| [`drops.py`](orbit_coins/graphics/drops.py) · [`art.py`](orbit_coins/graphics/art.py) | สไปรต์เหรียญ ดาวตก หางไฟ และแสงรอบวัตถุ |
| [`feedback.py`](orbit_coins/graphics/feedback.py) · [`frenzy_effects.py`](orbit_coins/graphics/frenzy_effects.py) | ข้อความคะแนน เอฟเฟกต์กระทบ และแสงสีรุ้ง |
| [`hazard_overlay.py`](orbit_coins/graphics/hazard_overlay.py) · [`event_icons.py`](orbit_coins/graphics/event_icons.py) | คำเตือน แถบเวลา และไอคอนเหตุการณ์ |
| [`hud.py`](orbit_coins/graphics/hud.py) · [`widgets.py`](orbit_coins/graphics/widgets.py) | แถบคะแนน ปุ่ม และชิ้นส่วนหน้าจอ |
| [`canvas.py`](orbit_coins/graphics/canvas.py) · [`shapes.py`](orbit_coins/graphics/shapes.py) · [`surfaces.py`](orbit_coins/graphics/surfaces.py) | พิกัดวาด รูปทรง และการปรับขนาดภาพ |
| [`palette.py`](orbit_coins/graphics/palette.py) · [`easing.py`](orbit_coins/graphics/easing.py) | สีและจังหวะการเคลื่อนไหวที่ใช้ร่วมกัน |

### หน้าจอและงานสนับสนุน

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`session.py`](orbit_coins/screens/session.py) · [`menu.py`](orbit_coins/screens/menu.py) · [`results.py`](orbit_coins/screens/results.py) | สลับหน้าจอ วาดเมนู และแสดงผลหลังจบรอบ |
| [`display.py`](orbit_coins/services/display.py) · [`window.py`](orbit_coins/services/window.py) | เลือกความละเอียด สลับเต็มจอ และแปลงพิกัดเมาส์ |
| [`audio.py`](orbit_coins/services/audio.py) · [`records.py`](orbit_coins/services/records.py) · [`typography.py`](orbit_coins/services/typography.py) | เสียง คะแนนสูงสุด และฟอนต์ |
| [`requirements.txt`](requirements.txt) · [`pyproject.toml`](pyproject.toml) · [`.gitignore`](.gitignore) | ไลบรารี การตั้งค่าเครื่องมือตรวจโค้ด และไฟล์ที่ Git ข้าม |

ไฟล์ประกอบอยู่ใน [`images/`](images/), [`sounds/`](sounds/), [`fonts/`](fonts/) และ [`docs/`](docs/) ฟอนต์ Barlow ใช้สัญญาอนุญาต OFL

### ตรวจโค้ด

ส่วนนี้สำหรับคนแก้เกม ชุดทดสอบจะจำลองการเล่นให้เองและบอกว่ากติกายังทำงานตามที่ตั้งใจไว้หรือเปล่า

| ชุดทดสอบ | ตรวจอะไร |
| --- | --- |
| [เลเวลและคอมโบ](tests/test_rules.py) | ขึ้นเลเวลเมื่อเก็บทองถึงเกณฑ์ และได้ตัวคูณตามจำนวนเหรียญที่เก็บติดกัน |
| [คะแนน ชีวิต และโบนัส](tests/test_round.py) | พลาดทองหรือชนเหรียญปลอมแล้วเสียอะไร ได้ชีวิตคืนเมื่อไร และคิดโบนัสจากเหตุการณ์ยังไง |
| [เหตุการณ์พิเศษ](tests/test_hazards.py) | มีช่วงเตือนก่อนดาวตกกับพายุเริ่ม หยุดตามเวลา และเว้นช่องให้หลบใน Comet Sweep |
| [เริ่มเกมจนเล่นรอบใหม่](tests/test_session.py) | กด Play พักและเล่นต่อ ใช้ชีวิตครบ ดูหน้าสรุป แล้วกด Play again เพื่อเริ่มรอบใหม่ |
| [บันทึกคะแนน](tests/test_records.py) | เกมที่แพ็กเป็นไฟล์เล่นบน Windows เขียนและอ่านคะแนนสูงสุดได้ |

เปิด PowerShell ในโฟลเดอร์เกม ติดตั้งเครื่องมือจาก [`requirements-dev.txt`](requirements-dev.txt) ครั้งแรก แล้วรันชุดทดสอบ

```powershell
py -3.13 -m pip install -r requirements-dev.txt
py -3.13 -m pytest
```

ถ้าเห็น `passed` แสดงว่ากรณีที่ตรวจผ่าน ก่อนแจกเกม ลองเปิดไฟล์ `.exe` บน Windows จริงสักรอบ เช็กเมาส์ เต็มจอ เสียง และความลื่นตอน Comet Sweep ซ้อนกับ Frenzy

คำสั่งสำหรับตรวจรูปแบบและคุณภาพโค้ด

```powershell
py -3.13 -m pip install ruff pylint
ruff check .
pylint my_game.py orbit_coins
```

### วัดเวลาในเกม

เปิดเกมด้วย `cProfile` เล่นฉากที่อยากตรวจ แล้วกด Quit เพื่อดูว่าเกมใช้เวลากับส่วนไหนมากที่สุด

```powershell
py -3.13 -m cProfile -s cumulative my_game.py
```

### สร้างไฟล์เล่นเกมสำหรับ Windows

ติดตั้งเครื่องมือสำหรับพัฒนาก่อน แล้วใช้ [`OrbitCoins.spec`](OrbitCoins.spec) แพ็กไฟล์เกมพร้อมภาพ เสียง และฟอนต์

```powershell
py -3.13 -m PyInstaller OrbitCoins.spec
```

เปิด `dist\OrbitCoins\OrbitCoins.exe` หรือบีบอัดทั้งโฟลเดอร์ `dist\OrbitCoins` ส่งให้คนอื่นเล่น ไฟล์ที่แพ็กแล้วเก็บคะแนนสูงสุดที่ `%LOCALAPPDATA%\OrbitCoins\best_score.json`

### ทำเอฟเฟกต์ด้วย Effekseer

ใช้ [Effekseer](https://effekseer.github.io/en/download.html) ออกแบบประกายไฟหรือแสงระเบิด ใน **Recorder** เลือก **Export as a single image** และตั้ง **Make transparent** เป็น **Original image** สำหรับเอฟเฟกต์โปร่งใสทั่วไป แล้วนำเฟรม PNG มาเล่นด้วย Pygame ดูตัวอย่างการตั้งค่าใน [คู่มือ Recorder](https://effekseer.github.io/Helps/18x/Tool/en/ToolReference/record.html)

[กลับไปสารบัญ](#สารบัญ)

---

<p align="center">โปรเจกต์นี้พัฒนาโดยมีผู้ช่วย AI สองตัว</p>

<table align="center">
  <tr>
    <td align="center" width="200">
      <a href="https://openai.com/codex/"><img src="https://github.com/openai.png" height="56" alt="โลโก้ OpenAI"></a><br>
      <b>Codex (ChatGPT)</b><br>
      <sub>Sol 6.2</sub>
    </td>
    <td align="center" width="200">
      <a href="https://claude.com/claude-code"><img src="https://cdn.jsdelivr.net/npm/@lobehub/icons-static-svg@latest/icons/claude-color.svg" height="56" alt="โลโก้ Claude"></a><br>
      <b>Claude Code</b><br>
      <sub>Sonnet 5.5</sub>
    </td>
  </tr>
</table>
