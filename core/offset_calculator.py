# [VD-02] TÍNH OFFSET. Chương 2 mục 2.2.4; Chương 3 mục 3.5.2 (đã đọc Word gốc).
# Input: khoảng cách, vận tốc, chu kỳ. Output: offset modulo chu kỳ.
def calculate_offsets(settings):
    return tuple((x / settings.design_speed) % settings.cycle for x in settings.positions)
