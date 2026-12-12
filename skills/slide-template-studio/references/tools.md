# Công cụ đi kèm

Ví dụ tính từ thư mục skill. Khi chạy ở nơi khác, dùng đường dẫn tuyệt đối tới script và giữ đầu ra trong dự án. Cần Python 3.10+ và lxml. Chỉ frames.py cần thêm numpy, opencv-python-headless hoặc OpenCV tương đương. Dùng môi trường có sẵn nếu đủ thư viện. Đọc README ở repo để cài thêm khi cần.

## Khảo sát

```sh
python scripts/deck.py inspect ref.pptx ref.json
python scripts/deck.py inspect draft.pptx draft.json
```

Đọc theo thứ tự trình chiếu, số trang bắt đầu từ 1. Mỗi trang có danh sách đối tượng, ID cục bộ, loại, chữ rút gọn, tọa độ EMU khi có, màu và font khai báo trực tiếp, hiệu ứng và chuyển trang. Thông tin này chưa tính đầy đủ kế thừa theme, master, biến đổi trong group hay tổng thời gian. Báo cáo có thể chứa nội dung riêng tư. Để nó trong thư mục làm việc.

## Kế hoạch hiệu ứng

Tạo plan.json theo các ID của chính bản draft sau khi dựng xong. Ví dụ dưới dùng hai cách trên hai trang. Chỉ đưa trang cần thay hiệu ứng vào kế hoạch. Trang còn lại giữ nguyên.

```json
{
  "slides": [
    {
      "page": 1,
      "duration": 350,
      "auto": [{"id": 2, "delay": 90}, {"id": 3, "delay": 295, "duration": 365}],
      "clicks": [[4, {"id": 5, "delay": 120}], [6]],
      "transition": "fade"
    },
    {
      "page": 2,
      "from": 4,
      "map": {"12": 3, "17": 6},
      "copy_transition": true
    }
  ]
}
```

- Trang 1 thay toàn bộ timing bằng Fade vào. Mỗi danh sách trong clicks là một lần bấm. Delay tính bằng mili giây từ đầu nhóm, duration tính bằng mili giây cho từng hiệu ứng. Mỗi ID cấp ngoài cùng chỉ dùng một lần. Để tĩnh bằng cách bỏ khỏi kế hoạch. Bỏ transition để giữ chuyển cảnh của draft.
- Trang 2 lấy timing trang 4 của ref. Map từng ID nguồn có trong hiệu ứng và danh sách build sang ID đích tương ứng, kể cả đối tượng kích hoạt. Kiểm tra loại shape, nội dung, tọa độ và cấu trúc đoạn tương thích. copy_transition mặc định false. Nếu true và nguồn không có chuyển cảnh, xóa chuyển cảnh đích. Không sao chép hiệu ứng chứa liên kết media, AlternateContent hoặc khác biệt cấu trúc phức tạp. Với các trường hợp đó, ưu tiên sửa trực tiếp bản sao mẫu trong PowerPoint.

```sh
python scripts/deck.py apply draft.pptx plan.json final.pptx --reference ref.pptx
python scripts/deck.py check final.pptx
```

Bỏ --reference khi chỉ tạo Fade. Dùng đường dẫn đầu ra chưa tồn tại. Chạy trên PPTX chuẩn, tránh macro và bản ký số. Công cụ kiểm tra XML, đích quan hệ nội bộ, ID hình và tham chiếu thời gian cơ bản. Có thể báo ID trùng khi bộ Office lưu nhiều phiên bản shape trong AlternateContent. Kiểm tra bằng PowerPoint trước khi kết luận. Công cụ không kiểm tra hiển thị, không xác minh đầy đủ schema hoặc mô phỏng trình chiếu.
