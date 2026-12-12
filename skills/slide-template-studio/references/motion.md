# Suy ra trình tự và tạo hiệu ứng

## Đọc chuyển động

1. Với video trên web, xem trong trình phát được phép hoặc dùng công cụ hiểu video. Với file cục bộ, có thể dùng script sau nếu có OpenCV. Chọn thư mục đầu ra mới.

```sh
python scripts/frames.py demo.mp4 scan --rate 3 --limit 240
python scripts/frames.py demo.mp4 detail --start 4.5 --end 6.5 --rate 20
```

2. Xem các ảnh sheet theo thứ tự trái sang phải, trên xuống dưới. Dùng frames.csv để tìm đoạn thay đổi rồi lấy mẫu dày hơn. Mức thay đổi trung bình có thể bỏ sót một nhãn nhỏ hoặc phản ánh con trỏ di chuyển. Kiểm tra thủ công các khung trước, trong và sau. Thời gian ước lượng từ FPS, có thể lệch với video biến tốc hoặc GIF. Nếu chạm giới hạn, lấy tiếp phần cần thiết bằng --start.
3. Với mỗi cảnh, ghi mốc vào trang, trạng thái ban đầu, vai trò đối tượng, thời điểm bắt đầu và kết thúc, hướng, thứ tự lớp, nhóm cùng xuất hiện, thời gian đứng yên và kiểu chuyển cảnh. Phân biệt chuyển trang với hiệu ứng trên một đối tượng. Ví dụ khung tiêu đề hiện từ 0,2 đến 0,55 giây, chữ hiện từ 0,35 đến 0,7 giây, sơ đồ nối bước sau khoảng dừng.
4. Coi thứ tự quan sát được khác với thao tác kích hoạt. Khoảng dừng không đủ để chứng minh có click. Ưu tiên thông tin người dùng và dữ liệu gốc của PowerPoint cho trigger. Khi video thể hiện phiên bản người dùng muốn hơn file gốc, ưu tiên nhịp video và nêu rõ khác biệt. Nếu chỉ có video, mặc định tự chạy phần trang trí, dùng click cho bước cần giải thích. Nêu các giả định.

## Ánh xạ sang trang mới

- Ghép theo vai trò, không ghép theo số thứ tự đối tượng. Mỗi bước sơ đồ gồm nút, nhãn, sticker và đường nối liên quan. Chỉ hiện mũi tên khi điểm xuất phát đã có và điểm đến sắp xuất hiện. Nền và lưới giữ tĩnh trừ khi mẫu yêu cầu khác.
- Với template động, ưu tiên sửa bản sao và giữ nguyên ID. Dùng chế độ copy trong [công cụ](tools.md) nếu hình đích tương thích. Kiểm tra vùng văn bản, tên đối tượng, mối quan hệ giữa trang và hướng đường chạy. Hiệu ứng phụ thuộc biểu đồ, media, nhiều trang hoặc đoạn văn có thể cần chỉnh trực tiếp bằng PowerPoint.
- Nếu chỉ có video hoặc ảnh, dùng công cụ hiệu ứng native phù hợp. Script đi kèm dựng được Fade tự động, theo lần bấm và chuyển trang Fade. Trường hợp hiệu ứng phức tạp không thể tái tạo, nêu hiệu ứng thay thế và mức độ sai khác. Với yêu cầu Strict, báo rõ giới hạn trước khi coi kết quả là hoàn chỉnh.
- Kiểm tra sau lần xuất cuối. Nếu có bản ghi phát thử, so sánh khung đầu, giữa và cuối với nguồn ở cùng tỷ lệ thời gian. Không nhúng video mẫu như một cách thay thế cho các đối tượng có thể sửa.
