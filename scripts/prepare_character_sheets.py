from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "img"
COLS = 4
ROWS = 3


def cell_edges(length: int, count: int) -> list[int]:
    return [round(index * length / count) for index in range(count + 1)]


def background_key(rgb: np.ndarray) -> np.ndarray:
    height, width, _ = rgb.shape
    border = max(4, min(width, height) // 20)
    left = np.median(rgb[:, :border, :], axis=1)
    right = np.median(rgb[:, -border:, :], axis=1)
    radius = max(2, height // 90)
    kernel = np.ones(radius * 2 + 1, dtype=np.float32)
    kernel /= kernel.sum()
    rows = np.arange(height, dtype=np.float32)
    left_smooth = np.stack(
        [np.convolve(np.pad(left[:, channel], radius, mode="edge"), kernel, mode="valid") for channel in range(3)],
        axis=1,
    )
    right_smooth = np.stack(
        [np.convolve(np.pad(right[:, channel], radius, mode="edge"), kernel, mode="valid") for channel in range(3)],
        axis=1,
    )
    across = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :, None]
    return left_smooth[:, None, :] * (1.0 - across) + right_smooth[:, None, :] * across


def remove_ground_shadow(rgb: np.ndarray, alpha: np.ndarray) -> None:
    height, width = alpha.shape
    mask = alpha > 0.5
    parents: list[int] = []
    runs: list[tuple[int, int, int, int]] = []
    previous: list[tuple[int, int, int]] = []

    def find(index: int) -> int:
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    def union(first: int, second: int) -> None:
        first_root, second_root = find(first), find(second)
        if first_root != second_root:
            parents[second_root] = first_root

    for y in range(height):
        indexes = np.flatnonzero(mask[y])
        if not len(indexes):
            previous = []
            continue
        cuts = np.flatnonzero(np.diff(indexes) > 1) + 1
        current = []
        for segment in np.split(indexes, cuts):
            left, right = int(segment[0]), int(segment[-1])
            index = len(parents)
            parents.append(index)
            for old_left, old_right, old_index in previous:
                if old_right + 1 < left:
                    continue
                if old_left - 1 > right:
                    break
                union(index, old_index)
            runs.append((y, left, right, index))
            current.append((left, right, index))
        previous = current

    components: dict[int, list[float]] = {}
    for y, left, right, index in runs:
        root = find(index)
        segment = rgb[y, left:right + 1]
        chroma = segment.max(axis=1) - segment.min(axis=1)
        stats = components.setdefault(root, [0, left, y, right, y, 0.0, 0.0])
        stats[0] += right - left + 1
        stats[1] = min(stats[1], left)
        stats[2] = min(stats[2], y)
        stats[3] = max(stats[3], right)
        stats[4] = max(stats[4], y)
        stats[5] += float(chroma.sum())
        stats[6] += float(segment.mean(axis=1).sum())

    shadows = set()
    for root, stats in components.items():
        area, left, top, right, bottom, chroma_sum, brightness_sum = stats
        component_width, component_height = right - left + 1, bottom - top + 1
        if (
            top >= height * 0.7
            and component_width >= component_height * 2.2
            and area >= 350
            and chroma_sum / area < 40
            and brightness_sum / area > 95
        ):
            shadows.add(root)

    if shadows:
        for y, left, right, index in runs:
            if find(index) in shadows:
                alpha[y, left:right + 1] = 0.0


def remove_background(cell: Image.Image) -> Image.Image:
    rgb = np.asarray(cell.convert("RGB"), dtype=np.float32)
    key = background_key(rgb)
    distance = np.sqrt(np.square(rgb - key).sum(axis=2))
    alpha = np.clip((distance - 9.0) / 29.0, 0.0, 1.0)
    remove_ground_shadow(rgb, alpha)

    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    brightness = rgb.mean(axis=2)
    lower_frame = np.arange(rgb.shape[0])[:, None] >= rgb.shape[0] * 0.76
    foreground_core = (distance > 34.0) | (chroma > 34.0)
    nearby_core = np.asarray(
        Image.fromarray(foreground_core.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(25))
    ) > 0
    detached_shadow = lower_frame & (chroma < 48) & ~nearby_core
    alpha[detached_shadow] = 0.0
    shadow = lower_frame & (chroma < 48) & (brightness > 165) & (distance < 58)
    alpha[shadow] *= np.clip((distance[shadow] - 20.0) / 38.0, 0.0, 1.0)

    # Remove the cream matte from translucent edge pixels to prevent a bright halo.
    safe_alpha = np.maximum(alpha, 0.08)[..., None]
    foreground = (rgb - key * (1.0 - alpha[..., None])) / safe_alpha
    foreground = np.clip(foreground, 0, 255).astype(np.uint8)
    rgba = np.dstack((foreground, np.round(alpha * 255).astype(np.uint8)))
    rgba[alpha <= 0.01, :3] = 0
    return Image.fromarray(rgba, "RGBA")


def process_sheet(source_name: str, output_name: str, baselines: list[int] | None = None) -> list[int]:
    source = Image.open(IMG / source_name).convert("RGB")
    x_edges = cell_edges(source.width, COLS)
    y_edges = cell_edges(source.height, ROWS)
    cell_width = round(source.width / COLS)
    cell_height = max(round(source.height / ROWS), max(y_edges[i + 1] - y_edges[i] for i in range(ROWS)))

    cells: list[list[Image.Image]] = []
    bounds: list[list[tuple[int, int, int, int] | None]] = []
    for row in range(ROWS):
        row_cells = []
        row_bounds = []
        for col in range(COLS):
            cell = source.crop((x_edges[col], y_edges[row], x_edges[col + 1], y_edges[row + 1]))
            cutout = remove_background(cell)
            core_alpha = cutout.getchannel("A").point(lambda value: 255 if value > 48 else 0)
            bbox = core_alpha.getbbox()
            row_cells.append(cutout)
            row_bounds.append(bbox)
        cells.append(row_cells)
        bounds.append(row_bounds)

    row_baselines = baselines or [
        max((box[3] for box in row if box is not None), default=cell_height)
        for row in bounds
    ]
    output = Image.new("RGBA", (cell_width * COLS, cell_height * ROWS), (0, 0, 0, 0))
    for row in range(ROWS):
        for col in range(COLS):
            cell = cells[row][col]
            bbox = bounds[row][col]
            if bbox is None:
                continue
            left, top, right, bottom = bbox
            art = cell.crop(bbox)
            target_y = max(0, min(cell_height - art.height, row_baselines[row] - art.height))
            target_x = (cell_width - art.width) // 2
            output.alpha_composite(art, (col * cell_width + target_x, row * cell_height + target_y))

    output.save(IMG / output_name, optimize=True)
    return row_baselines


def main() -> None:
    walk_baselines = process_sheet(
        "camera_club_three_character_walk_cycles.png",
        "cc_walk_sheet.png",
    )
    process_sheet(
        "camera_club_three_character_action_motions.png",
        "cc_action_sheet.png",
        walk_baselines,
    )
    print("Created img/cc_walk_sheet.png and img/cc_action_sheet.png")


if __name__ == "__main__":
    main()
