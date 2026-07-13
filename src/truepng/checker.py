import math
import statistics
from array import array
from collections.abc import Iterable

from PIL import Image

from .errors import TruePNGError
from .models import CheckerSpec


def _distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return math.sqrt(sum((a[index] - b[index]) ** 2 for index in range(3)))


def _border_points(width: int, height: int, step: int) -> Iterable[tuple[int, int]]:
    for x in range(0, width, step):
        yield x, 0
        if height > 1:
            yield x, height - 1
    for y in range(step, height - 1, step):
        yield 0, y
        if width > 1:
            yield width - 1, y


def detect_checker(image: Image.Image) -> CheckerSpec | None:
    rgb = image.convert("RGB")
    width, height = rgb.size
    if width < 8 or height < 8:
        return None
    pixels = rgb.load()
    step = max(1, min(width, height) // 256)
    points = list(_border_points(width, height, step))
    best = None
    max_cell = min(64, max(2, min(width, height) // 4))
    for cell in range(2, max_cell + 1):
        origins = range(cell) if cell <= 24 else range(0, cell, 2)
        for origin in origins:
            groups = [[], []]
            for x, y in points:
                parity = ((x - origin) // cell + (y - origin) // cell) & 1
                groups[parity].append(pixels[x, y])
            if min(map(len, groups)) < 8:
                continue
            colors = [tuple(round(statistics.median(channel)) for channel in zip(*group)) for group in groups]
            separation = _distance(colors[0], colors[1])
            if separation < 6:
                continue
            errors = [_distance(pixels[x, y], colors[((x - origin) // cell + (y - origin) // cell) & 1]) for x, y in points]
            median = statistics.median(errors)
            fit = sum(error <= max(8.0, median * 3.0 + 3.0) for error in errors) / len(errors)
            score = fit * min(1.0, separation / 8.0) / (1.0 + median / 4.0)
            if best is None or score > best[0]:
                deviation = statistics.median(abs(error - median) for error in errors)
                tolerance = min(48.0, max(8.0, median + 6.0 * max(1.0, deviation) + 4.0, separation * 1.4))
                best = score, cell, origin, colors, tolerance
    if best is None or best[0] < 0.5:
        return None
    score, cell, origin, colors, tolerance = best
    return CheckerSpec(cell, origin, origin, colors[0], colors[1], min(1.0, score), tolerance)


def _expected(spec: CheckerSpec, x: int, y: int) -> tuple[int, int, int]:
    parity = ((x - spec.origin_x) // spec.cell + (y - spec.origin_y) // spec.cell) & 1
    return spec.color1 if parity else spec.color0


def _flood(mask: bytearray, visited: bytearray, width: int, height: int, seeds: Iterable[int]) -> None:
    queue = array("I")
    for index in seeds:
        if mask[index] and not visited[index]:
            visited[index] = 1
            queue.append(index)
    while queue:
        index = queue.pop()
        x = index % width
        if x and mask[index - 1] and not visited[index - 1]:
            visited[index - 1] = 1
            queue.append(index - 1)
        if x + 1 < width and mask[index + 1] and not visited[index + 1]:
            visited[index + 1] = 1
            queue.append(index + 1)
        if index >= width and mask[index - width] and not visited[index - width]:
            visited[index - width] = 1
            queue.append(index - width)
        if index + width < len(mask) and mask[index + width] and not visited[index + width]:
            visited[index + width] = 1
            queue.append(index + width)


def unbake(image: Image.Image, spec: CheckerSpec) -> tuple[Image.Image, float]:
    rgb = image.convert("RGB")
    width, height = rgb.size
    pixels = rgb.load()
    count = width * height
    mask = bytearray(count)
    errors = array("f", [0.0]) * count
    for y in range(height):
        row = y * width
        for x in range(width):
            error = _distance(pixels[x, y], _expected(spec, x, y))
            errors[row + x] = error
            if error <= spec.tolerance:
                mask[row + x] = 1
    outer = bytearray(count)
    seeds = list(range(width)) + list(range((height - 1) * width, height * width))
    seeds.extend(y * width for y in range(1, height - 1))
    seeds.extend(y * width + width - 1 for y in range(1, height - 1))
    _flood(mask, outer, width, height, seeds)
    transparent = bytearray(outer)
    seen = bytearray(outer)
    for start in range(count):
        if not mask[start] or seen[start]:
            continue
        component = array("I", [start])
        seen[start] = 1
        cursor = 0
        min_x = max_x = start % width
        min_y = max_y = start // width
        parity = [0, 0]
        fit = 0
        while cursor < len(component):
            index = component[cursor]
            cursor += 1
            x, y = index % width, index // width
            min_x, max_x = min(min_x, x), max(max_x, x)
            min_y, max_y = min(min_y, y), max(max_y, y)
            parity[((x - spec.origin_x) // spec.cell + (y - spec.origin_y) // spec.cell) & 1] += 1
            expected = _expected(spec, x, y)
            alternate = spec.color0 if expected == spec.color1 else spec.color1
            fit += errors[index] + 2.0 <= _distance(pixels[x, y], alternate)
            neighbors = []
            if x:
                neighbors.append(index - 1)
            if x + 1 < width:
                neighbors.append(index + 1)
            if y:
                neighbors.append(index - width)
            if y + 1 < height:
                neighbors.append(index + width)
            for neighbor in neighbors:
                if mask[neighbor] and not seen[neighbor]:
                    seen[neighbor] = 1
                    component.append(neighbor)
        extent = max(max_x - min_x + 1, max_y - min_y + 1)
        minimum_area = max(12, spec.cell * spec.cell)
        parity_ratio = min(parity) / max(1, len(component))
        periodic_fit = fit / len(component)
        density = len(component) / ((max_x - min_x + 1) * (max_y - min_y + 1))
        if len(component) >= minimum_area and extent >= math.ceil(spec.cell * 1.5) and parity_ratio >= 0.12 and periodic_fit >= 0.65 and density >= 0.75:
            for index in component:
                transparent[index] = 1
    output = Image.new("RGBA", (width, height))
    target = output.load()
    residue = 0
    for y in range(height):
        row = y * width
        for x in range(width):
            index = row + x
            color = pixels[x, y]
            if transparent[index]:
                target[x, y] = (0, 0, 0, 0)
                continue
            error = errors[index]
            adjacent_transparent = (
                (x > 0 and transparent[index - 1])
                or (x + 1 < width and transparent[index + 1])
                or (y > 0 and transparent[index - width])
                or (y + 1 < height and transparent[index + width])
            )
            if adjacent_transparent and spec.tolerance < error < spec.tolerance * 2.5:
                alpha = max(1, min(254, round(255 * (error - spec.tolerance) / (spec.tolerance * 1.5))))
                background = _expected(spec, x, y)
                recovered = tuple(max(0, min(255, round((color[c] - (1 - alpha / 255) * background[c]) / (alpha / 255)))) for c in range(3))
                target[x, y] = (*recovered, alpha)
            else:
                target[x, y] = (*color, 255)
            if error <= spec.tolerance:
                residue += 1
    return output, residue / count


def require_checker(image: Image.Image) -> CheckerSpec:
    spec = detect_checker(image)
    if spec is None:
        raise TruePNGError("No reliable checkerboard pattern detected")
    return spec
