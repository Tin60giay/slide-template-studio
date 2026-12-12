# Slide Template Studio

Một skill cho Codex để tạo **PowerPoint có thể chỉnh sửa** từ nội dung và mẫu tham khảo. Mẫu có thể là link Canva, Google Slides, Figma, trang web, file PowerPoint, PDF, vài ảnh chụp, bảng màu, bản phác thảo hoặc mô tả bằng chữ. Nếu có video mẫu, skill dùng thêm thông tin về thứ tự, nhịp xuất hiện và chuyển cảnh.

## Cài trong Codex

Gửi dòng này cho Codex để cài từ GitHub.

```text
$skill-installer install https://github.com/Tin60giay/slide-template-studio/tree/main/skills/slide-template-studio
```

Hoặc tải [ZIP của repo](https://github.com/Tin60giay/slide-template-studio/archive/refs/heads/main.zip), giải nén rồi chép **thư mục con** [skills/slide-template-studio](skills/slide-template-studio) vào một trong hai vị trí sau.

| Phạm vi | Đường dẫn sau khi chép |
| --- | --- |
| Mọi dự án của bạn | `~/.agents/skills/slide-template-studio/SKILL.md` |
| Một dự án chung | `<repo>/.agents/skills/slide-template-studio/SKILL.md` |

Trên Windows, `~` là thư mục người dùng. Chỉ cần một cách cài. Mở cuộc trò chuyện mới và nhập `$slide-template-studio`. Nếu chưa thấy skill, khởi động lại Codex. Xem [hướng dẫn về skill của OpenAI](https://developers.openai.com/codex/skills/).

## Dùng thử

**Có link và video**

> Dùng $slide-template-studio tạo 12 slide tiếng Việt từ báo cáo đính kèm. Lấy bố cục và màu từ [link mẫu], xem video đính kèm ở giây 8–22 để dựng animation. Gen lại sticker về năng lượng mặt trời. Cho tôi duyệt bìa, trang số liệu và trang kết luận trước.

**Chỉ có ảnh**

> Dùng $slide-template-studio theo 3 ảnh này, chế độ Adaptive. Tạo 8 slide để trình bày trong 5 phút. Chọn hiệu ứng nhẹ và cho sơ đồ xuất hiện theo từng lần bấm.

**Chưa chọn template**

> Dùng $slide-template-studio với mẫu ô ly pastel v8. Soạn 6 slide giới thiệu cách phân loại rác tại trường, kèm sticker và ghi chú thuyết trình.

| Chế độ | Khi nên chọn |
| --- | --- |
| Strict | Muốn giữ sát bố cục và hiệu ứng của mẫu có sẵn |
| Adaptive (mặc định) | Muốn giữ phong cách và điều chỉnh cách kể theo nội dung |
| Creative | Muốn phát triển thêm từ một vài đặc điểm nhận diện |

## Khả năng và giới hạn

- Codex đọc tài liệu, chọn bố cục, dựng slide và tạo hình qua các công cụ có trên máy. Các script bên dưới hỗ trợ phân tích và xử lý hiệu ứng. Chạy riêng script sẽ không tự viết cả bài thuyết trình.
- Link cần xem được trong phiên làm việc. Mẫu bị giới hạn quyền có thể cần bản xuất, ảnh hoặc video. Không cần công khai tài liệu của bạn lên GitHub.
- File PPTX có thể cung cấp hiệu ứng gốc. Với video, Codex ước lượng nhịp và thao tác bấm từ các khung hình. Nếu chỉ có ảnh tĩnh thì hiệu ứng là đề xuất mới.
- Script có thể sao chép timing tương thích theo ID đối tượng hoặc tạo Fade tự động và theo click. Hiệu ứng gắn với media, cấu trúc phức tạp hoặc khác biệt giữa các ứng dụng có thể cần chỉnh thủ công.
- Hình tạo mới phụ thuộc vào công cụ tạo ảnh. Khi thiếu công cụ, skill có thể dùng hình vector đơn giản. Hãy dùng PowerPoint để kiểm tra bản trình chiếu thực tế.

## Công cụ Python

Dùng Python 3.10 trở lên. Cài các thư viện trong môi trường ảo của dự án nếu máy chưa có. Cài skill và cài thư viện Python là hai bước riêng. Nếu dùng Codex, có thể yêu cầu kiểm tra và cài các thư viện còn thiếu trong môi trường làm việc.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Các lệnh trên chạy từ thư mục gốc repo sau khi tải về. Nếu chỉ cài skill, cần `lxml` cho PowerPoint, `numpy` và `opencv-python-headless` để lấy khung hình video. Bỏ qua gói OpenCV nếu đã có cv2 tương thích. Các bài kiểm thử sử dụng thêm `python-pptx` và tự tạo đầu vào tạm.

- [Hướng dẫn skill](skills/slide-template-studio/SKILL.md)
- [Phân tích, sao chép, tạo và kiểm tra hiệu ứng PowerPoint](skills/slide-template-studio/references/tools.md)
- [Xem video và xác định thời điểm chuyển động](skills/slide-template-studio/references/motion.md)
- [Tạo sticker theo chủ đề](skills/slide-template-studio/references/stickers.md)
- [Mẫu ô ly pastel](skills/slide-template-studio/references/pastel-grid.md)

Repo chỉ chứa hướng dẫn, mã nguồn và kiểm thử. Để tài liệu riêng, link có mã truy cập, ảnh chụp, báo cáo JSON và đầu ra ở ngoài repo hoặc trong thư mục `work/` đã được Git bỏ qua.
