from pathlib import Path
from typing import Counter

import cv2
import numpy as np
from PIL import Image
from PIL.Image import Resampling


class ImageEnhancer:
    def __init__(self, path: Path) -> None:
        self.original_path = path
        self.new_path = Path(f"input_high/{self.original_path.name}")

    def normalization(self) -> None:
        self.cv2_img = cv2.normalize(
            self.cv2_img,
            None,
            0,
            255,
            cv2.NORM_MINMAX,
        )

    def remove_noise(self) -> None:
        self.cv2_img = cv2.fastNlMeansDenoisingColored(
            self.cv2_img,
            None,
            10,
            10,
            7,
            15,
        )

    def redefine_contours(self) -> None:
        self.cv2_img = cv2.cvtColor(self.cv2_img, cv2.COLOR_BGR2HSV)

        lower_light = np.array([0, 0, 185], dtype=np.uint8)
        upper_light = np.array([255, 255, 255], dtype=np.uint8)
        mask_light = cv2.inRange(self.cv2_img, lower_light, upper_light)
        cv2.imwrite(f"input_high/conteorns/light_{self.original_path.name}", mask_light)

        lower_text = np.array([0, 0, 0])
        upper_text = np.array([179, 255, 245])
        mask_text = cv2.inRange(self.cv2_img, lower_text, upper_text)
        cv2.imwrite(f"input_high/conteorns/text_{self.original_path.name}", mask_text)

        self.cv2_img = cv2.bitwise_xor(
            mask_light,
            cv2.bitwise_not(mask_text),
        )

    def redefine_stroke(self) -> None:
        kernel = np.ones((3, 3), np.uint8)
        self.cv2_img = cv2.erode(self.cv2_img, kernel, iterations=2)

    def gray_scale(self) -> None:
        self.cv2_img = cv2.cvtColor(self.cv2_img, cv2.COLOR_BGR2GRAY)

    def scaling(self) -> None:
        img = Image.open(self.original_path)
        img = img.resize((img.width * 2, img.height * 2), Resampling.LANCZOS)
        img.save(self.new_path, dpi=(1000, 1000))

    def binarization(self) -> None:
        # self.cv2_img = cv2.adaptiveThreshold(
        #     self.cv2_img,
        #     255,
        #     cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        #     cv2.THRESH_BINARY,
        #     11,
        #     2,
        # )
        _, self.cv2_img = cv2.threshold(
            self.cv2_img,
            180,
            255,
            cv2.THRESH_BINARY,
        )

    def most_frequent_color(self) -> tuple[np.uint8, np.uint8, np.uint8]:
        """
        Returns the most frequent color in the image (ignoring pure black and white).
        image: BGR image
        mask: optional mask to only consider a region
        """
        pixels = self.cv2_img.reshape(-1, 3)

        # Filter out black and white
        filtered = [
            tuple(p) for p in pixels if not (np.all(p <= 10) or np.all(p >= 245))
        ]

        count = Counter(filtered)
        return count.most_common(1)[0][0]

    def text_color(
        self,
        dominant_color: tuple[np.uint8, np.uint8, np.uint8],
    ) -> None:
        img = Image.open(self.new_path)
        img = img.convert("RGB")
        data = img.getdata()

        dominant_color = (
            int(dominant_color[2]),
            int(dominant_color[1]),
            int(dominant_color[0]),
        )

        new_image_data = []
        tolerance = 5
        for item in data:
            # change all dominant colors (also shades of dominant colors) pixels to black
            if all(abs(item[i] - dominant_color[i]) <= tolerance for i in range(3)):
                new_image_data.append((0, 0, 0))
            else:
                new_image_data.append(item)

        # update image data
        img.putdata(new_image_data)
        img.save(self.new_path)

        img.show()

    def run(self) -> None:
        self.scaling()

        self.cv2_img: cv2.typing.MatLike = cv2.imread(self.new_path)

        color = self.most_frequent_color()
        self.text_color(color)

        self.cv2_img: cv2.typing.MatLike = cv2.imread(self.new_path)

        self.remove_noise()

        self.binarization()
        # self.redefine_contours()
        # self.redefine_stroke()

        # self.gray_scale()

        # print(type(self.cv2_img))
        cv2.imwrite(self.new_path, self.cv2_img)


# def image_enhancer(img: ImageFile.ImageFile, path: Path) -> None:
#     # img = img.filter(ImageFilter.MedianFilter(size=3))


#     enhancer = ImageEnhance.Contrast(img)
#     img = enhancer.enhance(1.3)  # 1.0 = original, >1 increases contrast

#     enhancer = ImageEnhance.Brightness(img)
#     img = enhancer.enhance(1.1)  # brighten slightly

#     img = img.resize((img.width * 2, img.height * 2), Resampling.LANCZOS)

#     img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))

#     img.save(path)


#
