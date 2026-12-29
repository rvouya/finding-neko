# python Alat/kolase.py keluar.jpg nama1 nama2 ... (dari Logs/main_*.jpg)
import sys,os; from PIL import Image
L=[x for x in sys.argv[2:] if os.path.exists(f'Logs/main_{x}.jpg')]; c=Image.new('RGB',(1800,-(-len(L)//3)*338))
for i,n in enumerate(L): c.paste(Image.open(f'Logs/main_{n}.jpg').resize((600,338)),(i%3*600,i//3*338))
c.save('Logs/'+sys.argv[1]); print(L)
