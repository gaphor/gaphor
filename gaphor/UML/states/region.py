from gaphor.diagram.shapes import (
    Box,
    CssNode,
    Text,
    draw_top_separator,
    stretched_size,
)


def region_compartment(subject):
    if not subject:
        return

    for index, region in enumerate(subject.region):
        yield _create_region_compartment(region, index)


def _create_region_compartment(region, index):
    return CssNode(
        "region",
        region,
        Box(
            Text(
                text=lambda: region.name or "",
            ),
            draw=draw_top_separator,
        ),
    )


def region_at_height(item, region_heights, y):
    """Find the region at height `y`.

    `region_heights` are the minimal heights. If the item is larger,
    the regions are stretched to fill the item.
    """
    if not region_heights:
        return None

    available_height = sum(region_heights) + item.height - item.min_height
    stretched_height = stretched_size(region_heights, available_height)
    region_offset = item.height - available_height
    for region, h in zip(item.subject.region, region_heights, strict=False):
        region_offset += max(h, stretched_height)
        if y < region_offset:
            return region
    return None
