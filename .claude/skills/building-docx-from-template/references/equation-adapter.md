# Adapter phương trình

## Phạm vi

Adapter này xử lý block display có ranh giới rõ như `$$...$$` hoặc `\[...\]`, bằng lệnh OfficeCLI
native do agent viết trực tiếp. Markdown importer bỏ block equation không làm native equation, nên
đó không phải fallback hợp lệ. Đường chuẩn là `officecli add ... --type equation --prop
mode=display --prop formula=...` theo một anchor/sentinel đã query.

## Quy trình display equation

1. Tạo manifest cho từng block: ID/ordinal, nguyên văn payload, heading cha, text lân cận, formula
   hash, anchor đích, và trang/rủi ro phải soi.
2. Trên Markdown staging, thay block bằng sentinel duy nhất, ví dụ `[[OCLI_EQ:eq-004]]`; giữ source
   gốc bất biến và lưu ánh xạ trong `content-plan.md`.
3. Import staging, query đúng sentinel và hàng xóm. Chỉ dùng `--after` predecessor hoặc `--before`
   sentinel sau khi cách đặt đó đã diễn tập cho phiên bản OfficeCLI/template này.
4. Chạy lệnh native trên output staging. Query `equation`; với DOCX, `get` chỉ trả mode nên dùng text
   canonical từ query/document node cùng mode, số lượng và vị trí làm readback formula.
5. `validate`, xem trang equation và so marker/source theo manifest. Chỉ sau đó xoá sentinel, query
   lại hàng xóm, rồi promote staging copy.

## Parser và tính toàn vẹn công thức

Ưu tiên đưa nguyên văn formula nguồn vào parser. Nếu parser báo lỗi hoặc warning, dừng pha hiện tại;
không dùng `|| true` để tiếp tục. Một formula parser-compatible chỉ được thay thế khi mọi điều sau
được ghi vào manifest và `fidelity-delta.md`: source trước/sau, lý do, quy tắc đã diễn tập, và chứng
cứ rằng biến đổi không đổi nghĩa toán. Nếu không chứng minh được, giữ component là `UNSUPPORTED` và
xin quyết định người dùng; render đẹp không thay thế được chứng cứ này.

Không sửa một `oMathPara` theo index cũ sau khi có chèn/xoá. Query lại node output và dùng ID/path
hiện thời của staging cho mỗi repair.

## Inline math

`mode=inline` chỉ chứng minh rằng OfficeCLI append một `oMath` vào paragraph. Nó không tự chứng minh
việc đặt equation tại đúng vị trí giữa hai run text, cũng không tự bảo toàn định dạng run lân cận.
Vì vậy, `$...$` hoặc cú pháp inline khác là `UNSUPPORTED` cho đến khi template đó có một recipe đã
diễn tập: split/rebuild run có phạm vi, chèn ở vị trí chính xác, readback thứ tự run/equation và soi
toàn paragraph. Không để LaTeX inline nguyên văn ở output như một cách né verdict.
