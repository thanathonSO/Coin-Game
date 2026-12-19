# Orbit Coins · คู่มือผู้พัฒนา

[← กลับหน้าหลัก](../README.md)

เริ่มจากติดตั้งเครื่องมือแล้วรันเทสต์สักรอบ ถ้าจะปรับคะแนน ภาพ หรือเมนู ใช้ตารางโครงสร้างโค้ดหาไฟล์ที่เกี่ยวข้องได้เลย

## สารบัญ

- [เริ่มพัฒนา](#เริ่มพัฒนา)
- [เครื่องมือ](#เครื่องมือ)
- [ตรวจโค้ด](#ตรวจโค้ด)
- [โครงสร้างโค้ด](#โครงสร้างโค้ด)
  - [กติกาและการเคลื่อนที่](#กติกาและการเคลื่อนที่)
  - [ภาพและเอฟเฟกต์](#ภาพและเอฟเฟกต์)
  - [หน้าจอและงานสนับสนุน](#หน้าจอและงานสนับสนุน)
- [วัดเวลาในเกม](#วัดเวลาในเกม)
- [สร้างไฟล์เล่นเกมสำหรับ Windows](#สร้างไฟล์เล่นเกมสำหรับ-windows)
- [ทำเอฟเฟกต์ด้วย Effekseer](#ทำเอฟเฟกต์ด้วย-effekseer)

## เริ่มพัฒนา

ใช้ Python 3.13 เปิด PowerShell ที่โฟลเดอร์เกม แล้วติดตั้งไลบรารีจาก [requirements-dev.txt](../requirements-dev.txt) ไฟล์นี้รวมไลบรารีสำหรับเล่นเกม, pytest และ PyInstaller ไว้แล้ว

```powershell
py -3.13 -m pip install -r requirements-dev.txt
py -3.13 my_game.py
```

ถ้าใช้ macOS หรือ Linux ให้เปลี่ยน `py -3.13` เป็น `python3.13` ส่วนขั้นตอนสร้าง `.exe` ให้รันบน Windows

## เครื่องมือ

| | เครื่องมือ | ใช้ทำอะไร |
| :---: | --- | --- |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/python/python-original.svg" height="26" alt="โลโก้ Python"> | [Python](https://www.python.org/) | ภาษาที่ใช้เขียนเกม มี `cProfile` สำหรับวัดเวลาในตัว |
| <img src="https://raw.githubusercontent.com/lordmauve/pgzero/main/doc/_static/logo.svg" height="24" alt="โลโก้ Pygame Zero"> | [Pygame Zero](https://pygame-zero.readthedocs.io/) | จัดการลูปเกมและเรียกฟังก์ชันอัปเดตกับวาดภาพ |
| <img src="https://www.pygame.org/docs/_static/pygame_logo.png" height="23" alt="โลโก้ pygame"> | [pygame](https://www.pygame.org/) | จัดการหน้าต่าง อินพุต ภาพ และเสียง |
| <img src="https://numpy.org/images/logo.svg" height="26" alt="โลโก้ NumPy"> | [NumPy](https://numpy.org/) | จัดการข้อมูลพิกเซลสำหรับเอฟเฟกต์ภาพ |
| <img src="https://raw.githubusercontent.com/pytest-dev/design/master/pytest_logo/pytest_logo_notext.svg" height="26" alt="โลโก้ pytest"> | [pytest](https://docs.pytest.org/) | รันชุดทดสอบกติกาและลำดับการเล่น |
| <img src="https://raw.githubusercontent.com/astral-sh/ruff/main/docs/assets/bolt.svg" height="24" alt="โลโก้ Ruff"> | [Ruff](https://docs.astral.sh/ruff/) | เครื่องมือเสริมสำหรับตรวจรูปแบบและปัญหาในโค้ด |
| <img src="https://raw.githubusercontent.com/pylint-dev/pylint/main/doc/logo.svg" height="22" alt="โลโก้ Pylint"> | [Pylint](https://pylint.readthedocs.io/) | เครื่องมือเสริมสำหรับตรวจคุณภาพโค้ด |
| <img src="https://raw.githubusercontent.com/pyinstaller/pyinstaller.github.io/source/logos/pyinstaller-draft1a-35x35-trans.png" height="26" alt="โลโก้ PyInstaller"> | [PyInstaller](https://pyinstaller.org/) | แพ็กเกมพร้อมไฟล์ประกอบสำหรับ Windows |
| <img src="https://effekseer.github.io/images/top_logo.png" height="24" alt="โลโก้ Effekseer"> | [Effekseer](https://effekseer.github.io/en/) | เครื่องมือเสริมสำหรับออกแบบเอฟเฟกต์และส่งออกเป็นภาพ |

## ตรวจโค้ด

pytest จำลองสถานการณ์แล้วเทียบผลกับที่กำหนดไว้ เช่น พลาดเหรียญทองหนึ่งครั้งต้องเสียหนึ่งชีวิต พอแก้กติกาก็รันคำสั่งเดิมเพื่อตรวจว่าพฤติกรรมอื่นยังทำงานเหมือนเดิม

| ชุดทดสอบ | ตรวจอะไร |
| --- | --- |
| [เลเวลและคอมโบ](../tests/test_rules.py) | ขึ้นเลเวลเมื่อเก็บทองถึงเกณฑ์ และได้ตัวคูณตามจำนวนเหรียญที่เก็บติดกัน |
| [คะแนน ชีวิต และโบนัส](../tests/test_round.py) | ชีวิตที่เสียหรือได้คืน ตัวคูณเมื่อ Frenzy ซ้อนกับ Decoy Storm และโบนัสเมื่อหลบภัยได้ |
| [เหตุการณ์พิเศษ](../tests/test_hazards.py) | มีช่วงเตือนก่อนดาวตกกับพายุเริ่ม หยุดตามเวลา และเว้นช่องให้หลบใน Comet Sweep |
| [เริ่มเกมจนเล่นรอบใหม่](../tests/test_session.py) | กด Play พักและเล่นต่อ ใช้ชีวิตครบ ดูหน้าสรุป แล้วกด Play again เพื่อเริ่มรอบใหม่ |
| [บันทึกคะแนน](../tests/test_records.py) | จำลองการรันแบบแพ็กแล้ว ตรวจว่าเขียนและอ่านคะแนนสูงสุดจากโฟลเดอร์ข้อมูลผู้ใช้ได้ |
| [ไอเท็ม](../tests/test_powerups.py) | เวลาปล่อยไอเท็ม แม่เหล็กดูดเหรียญเฉพาะที่อยู่ใกล้ และโล่กันได้ครั้งเดียวโดยไม่เสียคะแนน |
| [การตั้งค่า](../tests/test_settings.py) | บันทึกและอ่านค่าเสียงกับเต็มจอ และรับมือไฟล์ที่ค่าเสีย |

หลังติดตั้งไลบรารีสำหรับพัฒนาแล้ว ให้รันจากโฟลเดอร์เกม

```powershell
py -3.13 -m pytest
```

ถ้าเห็น `passed` แสดงว่ากรณีที่ตรวจผ่าน ก่อนแจกเกม ลองเปิดไฟล์ `.exe` บน Windows จริงสักรอบ เช็กเมาส์ เต็มจอ เสียง และความลื่นตอน Comet Sweep ซ้อนกับ Frenzy

ถ้าต้องการเช็กรูปแบบและคุณภาพโค้ดด้วย ให้ติดตั้ง Ruff และ Pylint เพิ่ม

```powershell
py -3.13 -m pip install ruff pylint
py -3.13 -m ruff check .
py -3.13 -m pylint my_game.py orbit_coins
```

## โครงสร้างโค้ด

| ส่วน | หน้าที่ |
| --- | --- |
| [`my_game.py`](../my_game.py) | เปิดหน้าต่างเกมและรับอินพุต |
| [`orbit_coins/core/`](../orbit_coins/core/) | กติกา คะแนน การเคลื่อนที่ และเหตุการณ์ |
| [`orbit_coins/graphics/`](../orbit_coins/graphics/) | ภาพ แอนิเมชัน ไอคอน และเอฟเฟกต์ |
| [`orbit_coins/screens/`](../orbit_coins/screens/) | เมนู พักเกม และสรุปผล |
| [`orbit_coins/services/`](../orbit_coins/services/) | เสียง หน้าต่าง ฟอนต์ และบันทึกสถิติ |
| [`tests/`](../tests/) | ตรวจวิธีคิดคะแนน เหตุการณ์พิเศษ และการเล่นตั้งแต่เริ่มจนจบรอบ |

### กติกาและการเคลื่อนที่

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`config.py`](../orbit_coins/config.py) | ขนาดสนาม ขอบพื้น และตำแหน่งเลน |
| [`game.py`](../orbit_coins/core/game.py) | การชน การให้คะแนน ชีวิต และลำดับการเล่นหนึ่งรอบ |
| [`levels.py`](../orbit_coins/core/levels.py) | เกณฑ์เลเวล แรงโน้มถ่วง และจำนวนเหรียญปลอม |
| [`player.py`](../orbit_coins/core/player.py) | ความเร็วและการเบรกของยาน |
| [`coin.py`](../orbit_coins/core/coin.py) | จังหวะปล่อยและเส้นทางของเหรียญ |
| [`falling.py`](../orbit_coins/core/falling.py) | เลือกเลนและเวลาปล่อยเหรียญปกติ |
| [`combo.py`](../orbit_coins/core/combo.py) | เกณฑ์ตัวคูณและสถิติคอมโบ |
| [`round_state.py`](../orbit_coins/core/round_state.py) | คะแนน ชีวิต สถิติ และตัวจับเวลา |
| [`events.py`](../orbit_coins/core/events.py) | ข้อมูลเหตุการณ์ที่ใช้แสดงผล |
| [`hazards.py`](../orbit_coins/core/hazards.py) | ลำดับช่วงพัก คำเตือน และเหตุการณ์ |
| [`spawner.py`](../orbit_coins/core/spawner.py) | ปล่อยเหรียญปลอมและจัดแถวดาวตก |
| [`powerups.py`](../orbit_coins/core/powerups.py) | เวลาปล่อยไอเท็ม แม่เหล็กดูดเหรียญ และโล่กันเหรียญปลอม |

### ภาพและเอฟเฟกต์

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`playfield.py`](../orbit_coins/graphics/playfield.py) · [`sky.py`](../orbit_coins/graphics/sky.py) | ประกอบเฟรมเกมและเปลี่ยนบรรยากาศตามเลเวล |
| [`ship.py`](../orbit_coins/graphics/ship.py) · [`thruster.py`](../orbit_coins/graphics/thruster.py) · [`alien_face.py`](../orbit_coins/graphics/alien_face.py) · [`ship_breakup.py`](../orbit_coins/graphics/ship_breakup.py) | ยาน เปลวเครื่องยนต์ สีหน้า และแอนิเมชันก่อนขึ้นหน้าสรุป |
| [`drops.py`](../orbit_coins/graphics/drops.py) · [`art.py`](../orbit_coins/graphics/art.py) | สไปรต์เหรียญ ดาวตก หางไฟ และแสงรอบวัตถุ |
| [`feedback.py`](../orbit_coins/graphics/feedback.py) · [`frenzy_effects.py`](../orbit_coins/graphics/frenzy_effects.py) | ข้อความคะแนน เอฟเฟกต์กระทบ และแสงสีรุ้ง |
| [`power_effects.py`](../orbit_coins/graphics/power_effects.py) | ฟองโล่ วงแม่เหล็ก และแสงรอบไอเท็มที่กำลังตก |
| [`hazard_overlay.py`](../orbit_coins/graphics/hazard_overlay.py) · [`event_icons.py`](../orbit_coins/graphics/event_icons.py) | คำเตือน แถบเวลา และไอคอนเหตุการณ์ |
| [`hud.py`](../orbit_coins/graphics/hud.py) · [`widgets.py`](../orbit_coins/graphics/widgets.py) | แถบคะแนน ปุ่ม และชิ้นส่วนหน้าจอ |
| [`canvas.py`](../orbit_coins/graphics/canvas.py) · [`shapes.py`](../orbit_coins/graphics/shapes.py) · [`surfaces.py`](../orbit_coins/graphics/surfaces.py) | พิกัดวาด รูปทรง และการปรับขนาดภาพ |
| [`palette.py`](../orbit_coins/graphics/palette.py) · [`easing.py`](../orbit_coins/graphics/easing.py) | สีและจังหวะการเคลื่อนไหวที่ใช้ร่วมกัน |

### หน้าจอและงานสนับสนุน

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`session.py`](../orbit_coins/screens/session.py) · [`menu.py`](../orbit_coins/screens/menu.py) · [`results.py`](../orbit_coins/screens/results.py) | สลับหน้าจอ วาดเมนู และแสดงผลหลังจบรอบ |
| [`settings.py`](../orbit_coins/screens/settings.py) | หน้าตั้งค่าเสียงและเต็มจอ |
| [`display.py`](../orbit_coins/services/display.py) · [`window.py`](../orbit_coins/services/window.py) | เลือกความละเอียด สลับเต็มจอ และแปลงพิกัดเมาส์ |
| [`audio.py`](../orbit_coins/services/audio.py) · [`music.py`](../orbit_coins/services/music.py) | เสียงเอฟเฟกต์ และเพลงหลายชั้นที่ค่อย ๆ ผสมตามสถานการณ์ |
| [`records.py`](../orbit_coins/services/records.py) · [`settings.py`](../orbit_coins/services/settings.py) · [`storage.py`](../orbit_coins/services/storage.py) | คะแนนสูงสุด สถิติส่วนตัว ค่าที่ผู้เล่นตั้ง และตำแหน่งไฟล์ของผู้เล่น |
| [`typography.py`](../orbit_coins/services/typography.py) | ฟอนต์ |
| [`requirements.txt`](../requirements.txt) · [`pyproject.toml`](../pyproject.toml) · [`.gitignore`](../.gitignore) | ไลบรารี การตั้งค่าเครื่องมือตรวจโค้ด และไฟล์ที่ Git ข้าม |

ไฟล์ประกอบอยู่ใน [`images/`](../images/), [`sounds/`](../sounds/), [`music/`](../music/), [`fonts/`](../fonts/) และ [`docs/`](../docs/) ฟอนต์ Barlow ใช้สัญญาอนุญาต OFL

### เพลงประกอบ

เพลงทั้ง 4 ไฟล์ใน [`music/`](../music/) สังเคราะห์ด้วยโค้ดจาก [`tools/compose_music.py`](../tools/compose_music.py) ไม่มีปัญหาลิขสิทธิ์ ทุกไฟล์ยาวเท่ากัน (16 ห้อง, 100 BPM) เพื่อให้เล่นพร้อมกันแล้วจังหวะตรงกันตลอด

| ไฟล์ | เล่นเมื่อ |
| --- | --- |
| `menu_theme.ogg` | หน้าแรกและหน้าสรุปผล |
| `game_base.ogg` | ตลอดรอบ (กลอง เบส แพด) |
| `game_drive.ogg` | ดังขึ้นตามคอมโบ และเต็มที่ระหว่างพายุหรือดาวตก |
| `game_frenzy.ogg` | ระหว่าง Frenzy |

ถ้าจะแก้เพลง ให้ติดตั้ง `requirements-dev.txt` และ [FFmpeg](https://ffmpeg.org/) แล้วรัน

```powershell
py -3.13 tools/compose_music.py music
```

## วัดเวลาในเกม

เปิดเกมด้วย `cProfile` เล่นฉากที่อยากตรวจ แล้วกด Quit เพื่อดูว่าเกมใช้เวลากับส่วนไหนมากที่สุด

```powershell
py -3.13 -m cProfile -s cumulative my_game.py
```

## สร้างไฟล์เล่นเกมสำหรับ Windows

ติดตั้งเครื่องมือสำหรับพัฒนาก่อน แล้วใช้ [`OrbitCoins.spec`](../OrbitCoins.spec) แพ็กไฟล์เกมพร้อมภาพ เสียง และฟอนต์

```powershell
py -3.13 -m PyInstaller OrbitCoins.spec
```

เปิด `dist\OrbitCoins\OrbitCoins.exe` หรือบีบอัดทั้งโฟลเดอร์ `dist\OrbitCoins` ส่งให้คนอื่นเล่น ไฟล์ที่แพ็กแล้วเก็บคะแนนสูงสุดและค่าที่ตั้งไว้ที่ `%LOCALAPPDATA%\OrbitCoins\`

## ทำเอฟเฟกต์ด้วย Effekseer

ถ้าจะทำเอฟเฟกต์จากเฟรมภาพ ให้ใช้ [Effekseer](https://effekseer.github.io/en/download.html) ออกแบบประกายไฟหรือแสงระเบิด ใน **Recorder** เลือก **Export as a single image** และตั้ง **Make transparent** เป็น **Original image** สำหรับเอฟเฟกต์โปร่งใสทั่วไป แล้วนำเฟรม PNG มาเล่นด้วย Pygame ดูตัวอย่างการตั้งค่าใน [คู่มือ Recorder](https://effekseer.github.io/Helps/18x/Tool/en/ToolReference/record.html)

[กลับไปสารบัญ](#สารบัญ)
