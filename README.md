# Tiếng Trung 101

Ghi chú học tiếng Trung phổ thông (chữ giản thể) cho người Việt mới bắt đầu. Đây là ghi chú học cá nhân, không phải giáo trình chính thức, và có thể còn sai sót.

## Có gì trong trang

1. Lộ trình gợi ý 4 tuần.
2. Phát âm: 21 thanh mẫu, bảng vận mẫu, bốn thanh và thanh nhẹ, biến điệu, những âm người Việt hay đọc sai.
3. Chữ Hán: 8 nét cơ bản, 7 quy tắc thứ tự nét, 20 bộ thủ hay gặp, giản thể và phồn thể.
4. 150 từ HSK cấp 1 (danh sách HSK 2.0 năm 2012) xếp theo 12 chủ đề, mỗi từ có pinyin, âm Hán-Việt, nghĩa, câu ví dụ; cách tận dụng âm Hán-Việt và 12 từ "bạn giả".
5. 15 mẫu ngữ pháp cốt lõi, mỗi mẫu có công thức, ví dụ và một chỗ hay nhầm.
6. 40 mẫu câu cho 7 tình huống.
7. Thẻ ghi nhớ và bài trắc nghiệm chạy ngay trong trang.

## Cách dùng

- Mở `index.html` bằng trình duyệt. Mọi thứ nằm trong một file; không cần mạng, không cần cài gì.
- Nút **Nghe** đọc chữ Hán bằng giọng tiếng Trung có sẵn của máy. Máy không có giọng đó thì nút tự ẩn và trang có ghi rõ. Trang không dùng giọng chạy trên mạng.
- Thẻ đã thuộc và kết quả trắc nghiệm được lưu trong trình duyệt đang dùng (localStorage), không gửi đi đâu. Đổi máy hoặc xóa dữ liệu trình duyệt thì mất.
- Pinyin trên trang ghi 不 và 一 theo thanh đã biến điệu (bú shì, yí ge). Từ điển ghi thanh gốc bù, yī.

## Kiểm dữ liệu

```
python3 kiem-du-lieu.py            # kiểm dữ liệu nằm trong index.html
python3 kiem-du-lieu.py --tu-thu   # thêm: cố ý làm hỏng một bản sao để chắc bộ kiểm bắt được lỗi
```

Chỉ cần Python 3. Bộ kiểm xem mỗi mục có đủ trường không, pinyin có đúng luật viết không (âm tiết có thật, dấu thanh đúng chỗ, số âm tiết bằng số chữ Hán), có mục trùng không, và các con số ghi trên trang có khớp dữ liệu không. Nó không biết một chữ đọc là gì; việc đó được so với các nguồn dưới đây.

Sửa dữ liệu: tìm khối `<script type="application/json" id="du-lieu">` trong `index.html`, mỗi mục nằm trên một dòng. Sửa xong chạy lại bộ kiểm.

## Nguồn đã đối chiếu (25/12/2026)

| Nội dung | Nguồn | Cách so |
|---|---|---|
| Danh sách 150 từ, dạng phồn thể | Tệp Excel của Hanban năm 2012 và các tệp văn bản do hskhsk.com lưu: https://github.com/glxxyz/hskhsk.com/tree/main/data/lists | Khớp đủ 150 từ |
| Pinyin của từ và của mọi câu | CC-CEDICT: https://www.mdbg.net/chinese/dictionary?page=cc-cedict và Unihan: https://www.unicode.org/charts/unihan.html | Từng chữ, từng âm tiết |
| Âm Hán-Việt | Từ điển Hán Nôm: https://hvdic.thivien.net/ ; nguồn thứ hai: https://en.wiktionary.org/ | Từng chữ; cả 150 từ đều có trong Từ điển Hán Nôm |
| Bộ thủ của các chữ ví dụ | Unihan (kRSUnicode) | Từng chữ |
| Cặp giản thể, phồn thể | CC-CEDICT và Unihan | Từng cặp |
| Thứ tự nét của 7 chữ ví dụ | Từ điển Hán Nôm | Từng chữ |

Phần giải thích, câu ví dụ và lời dịch là tự viết, không chép từ giáo trình hay trang web nào.

Những chỗ chưa so được, hoặc phải tự chọn giữa nhiều cách đọc, nằm trong `CHUA-DOI-CHIEU.md`. Đáng chú ý nhất: các câu tiếng Trung tự viết chưa có người biết tiếng soát, và 87 chữ có nhiều âm Hán-Việt.

## Điều chưa làm

- Câu tiếng Trung mới được đọc lại một lượt bằng AI; chưa có người biết tiếng Trung soát toàn bộ.
- Chưa có hình thứ tự nét cho từng chữ và chưa có chỗ tập viết.
- Không có âm thanh thu sẵn; chất lượng đọc tùy giọng của máy.
- Mới có HSK cấp 1 theo bản 2.0; chưa theo bộ tiêu chuẩn HSK mới.
- Chưa có phần nghe hiểu và hội thoại dài.

## Các file

- `index.html`: trang, gồm cả CSS, JavaScript và dữ liệu.
- `kiem-du-lieu.py`: bộ kiểm dữ liệu.
- `CHUA-DOI-CHIEU.md`: danh sách chỗ chưa đối chiếu.
- `shots/`: ảnh chụp màn hình lúc kiểm, ở cỡ máy tính và điện thoại, sáng và tối.
