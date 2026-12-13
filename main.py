import pymupdf
from PIL import Image

metrika = pymupdf.open("input/metrikatetnak.pdf")


for page_number, page in enumerate(metrika):
    matrix = pymupdf.Matrix(7,7)
    pixmap = page.get_pixmap(matrix=matrix)

    if page_number < 3:
        pixmap.save(f'pages/page_{page_number}.png')

    if page_number >= 3 :
        img = Image.frombytes("RGB", [pixmap.width, pixmap.height], pixmap.samples)
        width, height = img.size
        middle = width//2 + 75
        left = img.crop((0, 0, middle, height))
        right = img.crop((middle, 0, width, height))

        left.save(f'pages/page_{page_number}_left.png')
        right.save(f'pages/page_{page_number}_right.png')


