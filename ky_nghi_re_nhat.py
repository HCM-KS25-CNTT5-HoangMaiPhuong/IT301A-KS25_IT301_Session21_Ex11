"""Tìm kỳ nghỉ k đêm liên tiếp rẻ nhất trong bảng giá từng đêm trên iVIVU: cửa sổ trượt kích thước cố định."""


def window_totals(nightly, k):
    """Tổng giá của mọi kỳ nghỉ k đêm liên tiếp; k > số đêm trả []; k <= 0 báo ValueError("số đêm phải lớn hơn 0")."""
    if k <= 0:
        raise ValueError("số đêm phải lớn hơn 0")
    if k > len(nightly):
        return []

    total = 0
    for i in range(k):
        total += nightly[i]
    totals = [total]
    for i in range(k, len(nightly)):
        # Cộng giá đêm mới và trừ giá đêm vừa rời cửa sổ.
        total = total + nightly[i] - nightly[i - k]
        totals.append(total)
    return totals


def _earliest_minimum(totals):
    """Tìm ngày đầu tiên có tổng giá thấp nhất trong các tổng đã tính."""
    if not totals:
        return None

    best_day, best_total = 0, totals[0]
    for day, total in enumerate(totals):
        # Chỉ thay khi rẻ hơn để giữ ngày sớm nhất nếu bằng giá.
        if total < best_total:
            best_day, best_total = day, total
    return best_day, best_total


def cheapest_stay(nightly, k):
    """Trả (ngày nhận phòng, tổng giá) của kỳ nghỉ k đêm rẻ nhất, bằng giá thì lấy ngày sớm nhất; không có kỳ nào thì None."""
    return _earliest_minimum(window_totals(nightly, k))


def stays_within(nightly, k, budget):
    """List ngày nhận phòng (tăng dần) của các kỳ nghỉ k đêm có tổng giá không vượt budget."""
    totals = window_totals(nightly, k)
    return [day for day, total in enumerate(totals) if total <= budget]


def stay_report(nightly, k, budget):
    """Hai dòng báo cáo cho khách; bảng giá không đủ k đêm thì trả một dòng thông báo."""
    totals = window_totals(nightly, k)
    best = _earliest_minimum(totals)
    if best is None:
        return [f"{k} đêm: bảng giá chỉ có {len(nightly)} đêm"]

    best_day, best_total = best
    days = ", ".join(str(day) for day, total in enumerate(totals) if total <= budget)
    return [
        f"{k} đêm rẻ nhất: nhận ngày {best_day}, tổng {best_total}",
        f"Vừa ngân sách {budget}: nhận ngày {days or 'không có ngày nào'}",
    ]


if __name__ == "__main__":
    nightly = [800, 800, 950, 1200, 1200, 800, 750, 750, 800, 950, 1300, 1300, 850, 700]
    for k, budget in [(3, 2500), (3, 2000), (14, 14000), (15, 9999)]:
        for line in stay_report(nightly, k, budget):
            print(line)
    try:
        stay_report(nightly, 0, 1000)
    except ValueError as error:
        print("Lỗi:", error)
