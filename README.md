# Giáo trình Linux Networking cho Embedded Software Engineer

Mở **[index.html](index.html)** trực tiếp trong trình duyệt để đọc 24 chương, làm bài
tập, xem lời giải, tra thuật ngữ và ghi chú. Không cần server hoặc cài thư viện để đọc.

- [Giáo trình đầy đủ dạng Markdown](linux-networking-roadmap.md)
- [Gói mã nguồn và lab](linux-networking-labs.zip)
- [Hướng dẫn chạy mã mẫu](labs/README.md)

Các chương chứa giảng giải, ví dụ, output minh họa, lab, bài tập và lời giải.
Nguồn bên ngoài chỉ để kiểm chứng/đọc thêm. Phần cài gói ban đầu cần repository
hoặc bộ cài offline; lab mạng nội bộ hoạt động không cần Internet.

HTML tự nhớ mục đang đọc, lưu checklist/câu trả lời/ghi chú trong localStorage và
cho phép xuất/nhập JSON. Khi đổi máy, trình duyệt hoặc đường dẫn mở file, hãy dùng
bản sao lưu. Mã source/capture/report cá nhân không được lưu trong localStorage.
Các khóa dữ liệu phiên bản cũ vẫn được hỗ trợ.

## Cấu trúc và cách cập nhật

```text
course/chapters/01.md ... 24.md  Nội dung gốc của từng chương
course/glossary.json             Thuật ngữ nội bộ
course/roadmap.json              Khung giai đoạn, câu hỏi tổng kết, metadata
course/template.html             Giao diện, JavaScript và CSS offline
labs/                           Mã mẫu, script, ruleset và behavior tests
tools/build_course.py           Sinh HTML, Markdown tổng hợp và ZIP
```

Chỉ cần build lại khi chỉnh nội dung/giao diện/mã lab:

```bash
python3 -m pip install -r requirements-build.txt
python3 tools/build_course.py
python3 tools/check_content.py
```

Directive `{{include:labs/ten-file}}` trong một chương sẽ nhúng **nội dung thật** của
file đó vào cả HTML và Markdown. Không sửa tay file sinh ra rồi build lại, vì nội
dung sẽ được thay bằng source trong course/ và labs/.

## Kiểm tra mã C

```bash
make -C labs test
```

Build mặc định có `-Wall -Wextra -Wpedantic -Werror`. Test dùng TCP/UDP loopback,
không cần sudo. Nó kiểm tra datagram bị cắt, partial/coalesced frame, message rỗng,
giới hạn payload, EOF/half-close, nhiều client, slow reader và telemetry retry.

Script namespace, nftables, tracefs và bài board cần thực hành riêng trên VM/board
có quyền phù hợp. Output minh họa trong sách được ghi rõ, không phải kết quả đo
cam kết cho mọi kernel/BSP. Không dùng benchmark veth thay kiểm chứng phần cứng.
