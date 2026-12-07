from pdi import Image
from pdi import StructElement
from pdi import Morphology


if __name__ == "__main__":
    pinguin = Image.get_data("~/Imagens/lena_gray.bmp")
    print(pinguin)

    Image.plot(pinguin)

    kernel = StructElement.any_shape(None, None, 3, 3, 1)

    erod_pinguin = Morphology.erosion(pinguin, kernel)

    Image.plot(erod_pinguin)

    recorder = Recorder()
