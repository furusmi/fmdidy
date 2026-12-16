from PIL import Image, ImageDraw


def censor(path):
    image = Image.open(path)
    draw = ImageDraw.Draw(image)
    censor_area = (0, 0, image.width, image.height)
    draw.rectangle(censor_area, fill="black")
    image.save(path)


def replace(path):
    image = Image.open("nitroplus-logo.png").convert("RGB")
    image.save(path, "WEBP", lossless=True, method=6)
    # 5 hours in x32dbg because the supposed ".png" file used for the logo is really a fucking webp restricted to a 65k buffer
