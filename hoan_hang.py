"""Hàng chờ xử lý yêu cầu hoàn hàng của Lazada: hai giải pháp xếp ưu tiên nhiều tiêu chí, đổi giải pháp, đo so sánh."""
import random
import timeit


def make_queue():
    """Có sẵn. Dữ liệu mẫu: list (mã, khách VIP, số ngày chờ, giá trị đơn nghìn đồng) theo thứ tự gửi yêu cầu."""
    return [("RT1001", False, 5, 450), ("RT1002", True, 2, 1200), ("RT1003", False, 5, 980),
            ("RT1004", True, 2, 1200), ("RT1005", False, 7, 150), ("RT1006", True, 4, 300)]


def comes_first(x, y):
    """True nếu yêu cầu x đứng trước hoặc ngang y: VIP trước, chờ lâu trước, giá trị lớn trước, mã nhỏ trước.

    So từng tiêu chí bằng if, không dựng tuple khóa.
    """
    # Tiêu chí 1: khách VIP đứng trước khách thường (VIP là True, nhưng giảm dần)
    if x[1] != y[1]:
        return x[1]
    # Tiêu chí 2: chờ lâu hơn đứng trước (số ngày giảm dần)
    if x[2] != y[2]:
        return x[2] > y[2]
    # Tiêu chí 3: giá trị đơn lớn hơn đứng trước (giảm dần)
    if x[3] != y[3]:
        return x[3] > y[3]
    # Tiêu chí 4: mã nhỏ hơn đứng trước (tăng dần); ngang nhau trả True để Merge sort ổn định
    return x[0] <= y[0]


def rank_v1(queue):
    """Giải pháp 1: Merge sort tự viết dùng comes_first; trả list MỚI theo thứ tự ưu tiên, không sửa queue."""
    items = list(queue)  # bản sao, không sửa hàng chờ gốc
    if len(items) <= 1:
        return items
    # Chia đôi, xếp đệ quy từng nửa rồi trộn
    mid = len(items) // 2
    left = rank_v1(items[:mid])
    right = rank_v1(items[mid:])
    merged = []
    i = j = 0
    # Trộn: lấy phần tử "đứng trước hoặc ngang" từ bên trái trước -> sắp xếp ổn định
    while i < len(left) and j < len(right):
        if comes_first(left[i], right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def rank_v2(queue):
    """Giải pháp 2: cùng kết quả với rank_v1 bằng một lần sorted với khóa tuple (không dùng reverse)."""
    # Không dùng tham số đảo chiều vì mã yêu cầu phải tăng dần trong khi 3 tiêu chí kia giảm dần:
    # đảo dấu từng tiêu chí trong tuple khóa, mã giữ nguyên để tận dụng tính ổn định của sorted.
    return sorted(queue, key=lambda r: (not r[1], -r[2], -r[3], r[0]))


def choose(which):
    """Trả hàm xếp của giải pháp which ("1" hoặc "2")."""
    which = which.strip()
    if which == "1":
        return rank_v1
    if which == "2":
        return rank_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def add_request(queue, code, vip_text, days_text, value_text):
    """Thêm yêu cầu vào cuối; trả mã. Kiểm tra theo thứ tự: mã (RT và 4 chữ số), trùng mã, VIP (c/k), số ngày (0-60), giá trị (1-100000)."""
    # 0. Chuẩn hóa mã: viết hoa, bỏ khoảng trắng hai đầu
    code = code.strip().upper()
    # 1. Mã yêu cầu: chữ RT và đúng 4 chữ số
    if len(code) != 6 or not code.startswith("RT") or not code[2:].isdigit():
        raise ValueError("Mã yêu cầu phải có dạng RT và 4 chữ số")
    # 2. Trùng mã
    for row in queue:
        if row[0] == code:
            raise ValueError("Mã yêu cầu đã có: " + code)
    # 3. Khách VIP: chỉ nhận c hoặc k
    vip_text = vip_text.strip().lower()
    if vip_text == "c":
        vip = True
    elif vip_text == "k":
        vip = False
    else:
        raise ValueError("Khách VIP phải nhập c hoặc k")
    # 4. Số ngày chờ: 0 đến 60
    try:
        days = int(days_text)
    except ValueError:
        raise ValueError("Số ngày chờ phải từ 0 đến 60")
    if not 0 <= days <= 60:
        raise ValueError("Số ngày chờ phải từ 0 đến 60")
    # 5. Giá trị đơn: 1 đến 100000 nghìn đồng
    try:
        value = int(value_text)
    except ValueError:
        raise ValueError("Giá trị đơn phải từ 1 đến 100000 (nghìn đồng)")
    if not 1 <= value <= 100000:
        raise ValueError("Giá trị đơn phải từ 1 đến 100000 (nghìn đồng)")
    queue.append((code, vip, days, value))
    return code


def process(queue, k_text, rank):
    """Xử lý k yêu cầu đầu theo thứ tự ưu tiên (rank là rank_v1 hoặc rank_v2): xóa khỏi queue, trả list đã xử lý.

    Các yêu cầu còn lại giữ thứ tự gửi.
    """
    if not queue:
        raise ValueError("Không còn yêu cầu nào")
    try:
        k = int(k_text)
    except ValueError:
        raise ValueError("Số yêu cầu phải từ 1 đến %d" % len(queue))
    if not 1 <= k <= len(queue):
        raise ValueError("Số yêu cầu phải từ 1 đến %d" % len(queue))
    # Xếp theo ưu tiên (không sửa queue) rồi lấy k mã đầu
    done = rank(queue)[:k]
    done_codes = {row[0] for row in done}
    # Xóa các yêu cầu đã xử lý khỏi hàng chờ; phần còn lại giữ thứ tự gửi
    queue[:] = [row for row in queue if row[0] not in done_codes]
    return done


def make_fake_queue(rng, count):
    """Có sẵn. Hàng chờ giả count yêu cầu."""
    return [("RT%06d" % k, rng.random() < 0.2, rng.randint(0, 30), rng.randint(1, 50) * 50) for k in range(count)]


def benchmark(sizes=(5000, 10000, 20000)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): xếp hàng chờ giả n yêu cầu (hạt giống 8)."""
    rng = random.Random(8)
    rows = []
    for n in sizes:
        data = make_fake_queue(rng, n)
        # Mỗi giải pháp đo riêng trên bản sao dữ liệu như nhau
        t1 = timeit.timeit(lambda: rank_v1(data), number=1) * 1000
        t2 = timeit.timeit(lambda: rank_v2(data), number=1) * 1000
        rows.append((n, t1, t2))
    return rows
