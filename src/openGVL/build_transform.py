import torchvision.transforms as torchvision
from torchvision.transforms.functional import InterpolationMode

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def build_transform(input_size: int) -> torchvision.Compose:
    mean, std = IMAGENET_MEAN, IMAGENET_STD
    return torchvision.Compose(
        [
            torchvision.Lambda(
                lambda img: img.convert("RGB") if img.mode != "RGB" else img,
            ),
            torchvision.Resize(
                (input_size, input_size),
                interpolation=InterpolationMode.BICUBIC,
            ),
            torchvision.ToTensor(),
            torchvision.Normalize(mean=mean, std=std),
        ],
    )
