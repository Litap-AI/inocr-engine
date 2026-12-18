from PIL import Image

from visual_inspector import bbox_values, draw_overlay


def test_bbox_values_accepts_indra_line_box():
    assert bbox_values([10, 20, 110, 60]) == (10.0, 20.0, 110.0, 60.0)


def test_bbox_values_accepts_layout_block_dict():
    assert bbox_values({"bbox": [1, 2, 30, 40]}) == (1.0, 2.0, 30.0, 40.0)


def test_bbox_values_rejects_invalid_boxes():
    assert bbox_values([10, 20, 5, 60]) is None
    assert bbox_values([1, 2, "x", 4]) is None


def test_draw_overlay_returns_image_with_same_dimensions():
    source = Image.new("RGB", (200, 100), "white")
    lines = [{"box": [10, 10, 100, 30], "text": "Sample"}]
    result = draw_overlay(source, lines, "line", selected=0)
    assert result.size == source.size
    assert result.getpixel((10, 10)) != source.getpixel((10, 10))


def test_source_page_image_reads_original_upload_bytes():
    from io import BytesIO

    from visual_inspector import source_page_image

    buffer = BytesIO()
    Image.new("RGB", (80, 40), "white").save(buffer, format="PNG")
    result = {
        "_source_bytes": buffer.getvalue(),
        "_source_suffix": ".png",
        "source": "sample.png",
    }
    page = {"page": 0}
    preview = source_page_image(result, page)
    assert preview.size == (80, 40)
    assert preview.mode == "RGB"
