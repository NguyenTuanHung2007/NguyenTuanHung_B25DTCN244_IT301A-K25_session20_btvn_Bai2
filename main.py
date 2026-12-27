"""Chương trình menu dòng lệnh hàng chờ hoàn hàng Lazada. Chạy: python main.py"""
from hoan_hang import make_queue, choose, add_request, process, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== LAZADA - YÊU CẦU HOÀN HÀNG =====")
    print("1. Xem hàng chờ theo ưu tiên")
    print("2. Thêm yêu cầu")
    print("3. Xử lý k yêu cầu")
    print("4. Chọn giải pháp")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. RT1006 | VIP | chờ 4 ngày | 300k"."""
    for k, (code, vip, days, value) in enumerate(rows, 1):
        print("%d. %s | %s | chờ %d ngày | %dk" % (k, code, "VIP" if vip else "thường", days, value))


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 1; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    queue = make_queue()
    current = "1"  # giải pháp đang dùng: 1 = Merge sort tự viết, 2 = sorted khóa tuple
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            # Chức năng 1: xem hàng chờ theo ưu tiên bằng giải pháp đang dùng
            rank = choose(current)
            show_rows(rank(queue))
        elif choice == "2":
            # Chức năng 2: thêm yêu cầu mới
            try:
                code = input("Mã yêu cầu: ")
                vip_text = input("Khách VIP (c/k): ")
                days_text = input("Số ngày chờ: ")
                value_text = input("Giá trị đơn (nghìn đồng): ")
                code = add_request(queue, code, vip_text, days_text, value_text)
                print("Đã thêm " + code)
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "3":
            # Chức năng 3: xử lý k yêu cầu đầu theo ưu tiên
            try:
                if not queue:
                    raise ValueError("Không còn yêu cầu nào")
                k_text = input("Số yêu cầu cần xử lý: ")
                rank = choose(current)
                done = process(queue, k_text, rank)
                print("Đã xử lý:")
                show_rows(done)
                print("Còn %d yêu cầu" % len(queue))
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "4":
            # Chức năng 4: chọn giải pháp xếp ưu tiên
            print("1. Merge sort tự viết")
            print("2. sorted với khóa tuple")
            which = input("Chọn giải pháp (1-2): ")
            try:
                choose(which)
                current = which.strip()
                print("Đang dùng giải pháp " + current)
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "5":
            # Chức năng 5: đo thời gian hai giải pháp
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, t1, t2 in benchmark():
                print("%d | %.1f | %.1f" % (n, t1, t2))
        elif choice == "6":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
