from __future__ import annotations
from PIL import Image, ImageDraw
import numpy as np
import heapq

class QuadTreeNode:
    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        R: int,
        G: int,
        B: int,
        variance: float = 0.0,
    ):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color: tuple[int, int, int] = (R, G, B)
        self.children: list[QuadTreeNode] = []
        self.variance = variance

    def is_leaf(self) -> bool:
        return len(self.children) == 0

    def can_split(self) -> bool:
        return self.width > 1 or self.height > 1

    def split(self, prefix_sum: np.ndarray, prefix_sum_sq: np.ndarray) -> None:
        half_w = self.width // 2
        half_h = self.height // 2

        quadrants = [
            (self.x, self.y, half_w, half_h),                                      # NW
            (self.x + half_w, self.y, self.width - half_w, half_h),                # NE
            (self.x, self.y + half_h, half_w, self.height - half_h),               # SW
            (self.x + half_w, self.y + half_h, self.width - half_w, self.height - half_h),  # SE
        ]

        for x, y, w, h in quadrants:
            if w > 0 and h > 0:
                (avg_r, avg_g, avg_b), variance = query_region(prefix_sum, prefix_sum_sq, x, y, w, h)
                child = QuadTreeNode(x, y, w, h, int(avg_r), int(avg_g), int(avg_b), variance)
                self.children.append(child)


def compute_region_stats(pixels: np.ndarray, x: int, y: int, w: int, h: int) -> tuple[tuple[int, int, int], float]:
    region = pixels[y:y+h, x:x+w]
    red = region[:, :, 0]
    green = region[:, :, 1]
    blue = region[:, :, 2]
    avg_r = np.mean(red)
    avg_g = np.mean(green)
    avg_b = np.mean(blue)
    var_r = np.var(red)
    var_g = np.var(green)
    var_b = np.var(blue)
    total_var = (var_r + var_g + var_b)/3
    return (avg_r, avg_g, avg_b), total_var


def queue_loop(path: str, num_iterations: int) -> QuadTreeNode:
    img = Image.open(path).convert("RGB")
    pixels = np.array(img)
    w, h = img.size

    prefix_sum, prefix_sum_sq = build_prefix_sums(pixels)

    # get average of whole image, for the root node
    (avg_r, avg_g, avg_b), total_var = query_region(prefix_sum, prefix_sum_sq, 0, 0, w, h)
    root = QuadTreeNode(0, 0, w, h, int(avg_r), int(avg_g), int(avg_b), total_var)
    q = []

    heapq.heappush(q, (-root.variance, id(root), root))

    for _ in range(num_iterations):
        if not q:
            break

        neg_var, _, node = heapq.heappop(q)

        if not node.can_split():
            continue
        node.split(prefix_sum, prefix_sum_sq)
        for child in node.children:
            heapq.heappush(q, (-child.variance, id(child), child))

    return root


def render(
    root: QuadTreeNode,
    width: int,
    height: int,
    outline: tuple[int, int, int] | None = None
) -> Image.Image:
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    leaves = get_leaves(root)
    for leaf in leaves:
        draw.rectangle(
            [leaf.x, leaf.y, leaf.x + leaf.width - 1, leaf.y + leaf.height - 1],
            fill=leaf.color,
            outline=outline
        )
    return img


def get_leaves(node: QuadTreeNode) -> list[QuadTreeNode]:
    if node.is_leaf():
        return [node]
    leaves = []
    for child in node.children:
        leaves.extend(get_leaves(child))
    return leaves


def build_prefix_sums(pixels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    h, w, _ = pixels.shape

    # Pad with zeros on top and left for easier boundary handling
    prefix_sum = np.zeros((h + 1, w + 1, 3), dtype=np.float64)
    prefix_sum_sq = np.zeros((h + 1, w + 1, 3), dtype=np.float64)

    pixels_float = pixels.astype(np.float64)
    prefix_sum[1:, 1:, :] = np.cumsum(np.cumsum(pixels_float, axis=0), axis=1)
    prefix_sum_sq[1:, 1:, :] = np.cumsum(np.cumsum(pixels_float ** 2, axis=0), axis=1)

    return prefix_sum, prefix_sum_sq


def query_region(prefix_sum, prefix_sum_sq, x, y, w, h) -> tuple[tuple[int, int, int], float]:
    # x1, y1 = top-left
    # x2, y2 = bottom-right inclusive
    x1, y1 = x + 1, y + 1
    x2, y2 = x + w, y + h
    count = w * h

    # Sum for each channel using the 4-corner formula
    total = (prefix_sum[y2, x2]
           - prefix_sum[y1-1, x2]
           - prefix_sum[y2, x1-1]
           + prefix_sum[y1-1, x1-1])

    # Same for squared
    total_sq = (prefix_sum_sq[y2, x2]
              - prefix_sum_sq[y1-1, x2]
              - prefix_sum_sq[y2, x1-1]
              + prefix_sum_sq[y1-1, x1-1])

    mean = total / count  # shape (3,) for RGB
    variance = (total_sq / count) - (mean ** 2)
    avg_variance = np.mean(variance)

    return (int(mean[0]), int(mean[1]), int(mean[2])), avg_variance


def compress_to_gif(
    path: str,
    num_iterations: int,
    output_path: str,
    frame_interval: int = 50,
    outline: tuple[int, int, int] | None = None,
    frame_duration: int = 100,
) -> None:
    """
    Run compression and save progressive frames as a GIF.

    Args:
        path: Input image path
        num_iterations: Total splits to perform
        output_path: Output GIF path
        frame_interval: Capture a frame every N iterations
        outline: Optional outline color for cell borders
        frame_duration: Milliseconds per frame in the GIF
    """
    img = Image.open(path).convert("RGB")
    pixels = np.array(img)
    w, h = img.size

    prefix_sum, prefix_sum_sq = build_prefix_sums(pixels)

    (avg_r, avg_g, avg_b), total_var = query_region(prefix_sum, prefix_sum_sq, 0, 0, w, h)
    root = QuadTreeNode(0, 0, w, h, int(avg_r), int(avg_g), int(avg_b), total_var)
    q = []
    heapq.heappush(q, (-root.variance, id(root), root))

    frames = []

    # Capture initial frame (single color)
    frames.append(render(root, w, h, outline))

    for i in range(num_iterations):
        if not q:
            break

        neg_var, _, node = heapq.heappop(q)

        if not node.can_split():
            continue
        node.split(prefix_sum, prefix_sum_sq)
        for child in node.children:
            heapq.heappush(q, (-child.variance, id(child), child))

        # Capture frame at intervals
        if (i + 1) % frame_interval == 0:
            frames.append(render(root, w, h, outline))

    # Capture final frame
    frames.append(render(root, w, h, outline))

    # Save as GIF
    frames[0].save(
        output_path,
        save_all=True,
        append_images=frames[1:],
        duration=frame_duration,
        loop=0
    )
