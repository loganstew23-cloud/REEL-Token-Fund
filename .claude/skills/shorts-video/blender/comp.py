import sys
from PIL import Image, ImageFilter
fg = Image.open(sys.argv[1]).convert('RGBA'); W, H = fg.size
bg = Image.open(sys.argv[2]).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(W * 0.011))
bg.paste(fg, (0, 0), fg); bg.save(sys.argv[3], quality=95)
