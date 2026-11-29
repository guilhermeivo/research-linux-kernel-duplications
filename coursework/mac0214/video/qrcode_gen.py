import qrcode

data = "https://gitlab.com/ccsl-usp/codev/arkanjo-tool"

qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_L,
    box_size=12,
    border=4,
)

qr.add_data(data)
qr.make(fit=True)

img = qr.make_image(fill_color="white", back_color="transparent")

img.save("qrcode.png")
