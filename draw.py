from PIL import Image, ImageDraw


def censor(path):
    image = Image.open(path)
    draw = ImageDraw.Draw(image)
    censor_area = (0, 0, image.width, image.height)
    draw.rectangle(censor_area, fill="pink")
    image.save(path)


def replace(path):
    image = Image.open("nitroplus-logo.png")
    image.save(path)