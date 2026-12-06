from pdi_lib.pdi import Image
from pdi_lib.pdi import Morphology

if __name__ == "__main__":
    pinguin = Image.get_data("~/Imagens/lena_gray.bmp")
    print(pinguin)

    Image.plot(pinguin)
