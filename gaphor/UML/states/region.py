from gaphor.diagram.shapes import Box, CssNode, Text, draw_top_separator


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
    """Find the region at height `y`."""
    region_offset = item.height - sum(region_heights)
    for region, h in zip(item.subject.region, region_heights, strict=False):
        region_offset += h
        if y < region_offset:
            return region
    return None
