# Ganti foto di poster dengan kucing munchkin. Ulangi setelah kota_unity.py membuat plang_warna.png lagi.
from PIL import Image
p='Assets/Model/plang_warna.png'; a=Image.open(p); f=Image.open('Logs/foto_kucing.jpg').convert(a.mode).resize((256,256),Image.LANCZOS).rotate(180); a.paste(f,(41,128)); a.save(p)
a.crop((0,0,340,486)).rotate(180).save('Logs/poster.png')
