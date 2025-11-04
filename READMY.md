# Sử dụng GA cho bài toán VRPB

## Tính năng
- Xử lý khách hàng linehaul (giao hàng) và khách hàng backhaul (thu hồi hàng).
- Xem xét giới hạn sức chứa của xe.
- Tuân thủ thời gian phục vụ tối thiểu và tối đa cho từng khách hàng.
- Áp dụng Thuật toán Di truyền với:
- Crossover và mutation tùy chỉnh.
- Tournament selection để chọn cá thể cha mẹ.
- Elitism giữ lại cá thể tốt nhất.
- Tùy chọn local search 2-opt cải thiện lộ trình.
- Hàm đánh giá (fitness) phạt các lộ trình trễ giờ.
- Hiển thị lộ trình xe trên đồ thị.

## Tổng quan code
- Ma trận khoảng cách
- Phân loại khách hàng
- Tách lộ trình: Chia dãy khách hàng thành các tuyến xe thỏa mãn điều kiện: capacity, linehaul trước backhaul, thời gian phục vụ
- Hàm fitness: Phạt lộ trình trễ giờ nặng
- GA: Khởi tạo, chọn lọc, lai ghép, đột biến, local search
- Local search: tối ưu hóa từng tuyến xe riêng lẻ, 2-opt cải thiện từng tuyến xe (tăng thời gian tính toán)
- Hiển thị

## Tham số
pop_size: Kích thước quần thể (mặc định: 80)
generations: Số thế hệ (mặc định: 300)
pc: Xác suất crossover (mặc định: 0.85)
pm: Xác suất mutation (mặc định: 0.25)
elitism: Giữ cá thể tốt nhất (True/False)
local_search_prob: Xác suất áp dụng local search 2-opt (mặc định: 0.35)


# Sử dụng LNS 

- Khởi tạo 
- Tạo các tuyến xe ban đầu bằng cách chèn lần lượt linehaul rồi backhaul, đảm bảo không vượt quá vehicle capacity.
- Large Neighborhood Search: 
    - Destroy: Chọn ngẫu nhiên 1 tuyến và loại bỏ toàn bộ khách hàng trong tuyến đó.
    - Repair: Chèn lại khách hàng đã loại bỏ vào các tuyến hiện có dựa trên regret heuristic, ưu tiên các chèn làm tăng quãng đường ít nhất.
    - Lặp lại quá trình destroy & repair trong một số vòng lặp (default 500 iterations), lưu trữ giải pháp tốt nhất.
- Tính toán chi phí:
    - route_distance: Quãng đường từng tuyến (tính từ depot → khách hàng → depot).
    - total_distance(solution): Tổng quãng đường của tất cả tuyến.
- Hiển thị 

# Sử dụng LKH3

- Tính ma trận khoảng cách
- Phân tách khách hàng thành linehaul, backhaul
- Khởi tạo tuyến ban đầu: Lấy depot làm điểm xuất phát, chèn lần lượt các khách linehaul vào tuyến, đảm bảo không vượt quá capacity, sau khi chèn hết linehaul, chèn backhaul vào cùng tuyến.
- Cải thiện bằng LKH3
- Tính chi phí
- Hiển thị