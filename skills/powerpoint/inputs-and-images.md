# Nguồn đầu vào & xử lý ảnh

Đọc file này khi: (a) đầu vào không phải prompt thuần — có file markdown/docx/xlsx/csv/pdf; (b) slide cần dùng ảnh.

Mọi phiên dựng deck phải bắt đầu từ `inputs/<ten-deck>-request.md` theo [RULE.md](RULE.md) mục 0. File request liên kết tới đúng tài liệu đầu vào cần dùng; không tự quét rồi lấy mọi file trong `inputs/` làm nguồn.

---

## 1. Markdown / text

Đọc file, chuyển đổi **linh hoạt theo ngữ nghĩa** (không map cứng 1-1):

- `#` / `##` → ứng viên title/section, **không map 1 heading = 1 slide**. Gộp các heading mỏng và chỉ tách khi slide mới đạt minimum-content gate + slide budget.
- Bullets → ứng viên reveal steps: bullet ngắn gom hiện cùng một click (`withPrevious`); bullet dài nhiều ý → step riêng. Một slide không quá ~5 reveal steps.
- Bảng markdown → `table --prop data=...`; số liệu kể được bằng biểu đồ thì ưu tiên `chart` (xem bảng chọn chart trong [layout-library.md](layout-library.md)).
- Code block → code panel (pattern 12, [layout-library.md](layout-library.md)).
- Blockquote → quote slide (pattern 13).
- Link ảnh trong md → nhúng qua `picture` nếu file tồn tại local (xử lý theo mục 2 dưới đây).
- Trung thành nội dung gốc; chỉ tóm tắt khi quá dài cho một slide — và nói rõ cho người dùng chỗ nào đã rút gọn.
- **Section vượt ngân sách density**: rút gọn/chuyển visual trước; chỉ tách khi cả hai slide sau tách đạt minimum-content gate và không vượt slide budget.

## 2. `.docx` / `.xlsx`

Đọc bằng chính OfficeCLI — `view <file> text`, `view <file> outline`, `get <file> <path>` — rồi đưa nội dung vào slide. Bảng Excel có thể lấy số liệu thẳng cho `chart` (`data=`/`categories=`).

## 3. `.csv` / `.tsv`

Nội dung đưa thẳng vào `--prop data=` của table/chart: cách dòng bằng `;`, cách cột bằng `,`, cell chứa dấu phẩy đặt trong `"..."`:

```
add deck.pptx '/slide[N]' --type table --prop data='Tên,Doanh thu;"Acme, Inc.",120'
```

## 4. `.pdf`

OfficeCLI không đọc PDF. Đừng giả vờ đọc được — đề nghị người dùng export sang `.docx`/ảnh, hoặc paste nội dung text.

---

## 5. Xử lý ảnh — không resample, crop bằng toán

OfficeCLI nhúng ảnh gốc nguyên vẹn và **không render/resample pixel** — crop trong PPTX là metadata, PowerPoint crop lúc hiển thị và người dùng chỉnh lại được. Mờ/xấu chỉ xảy ra khi upscale ảnh nhỏ thành to hoặc tính crop sai.

**Trước khi đặt ảnh: mở file ảnh ra xem trước** (qua Read tool nếu đọc được) và chọn cách xử lý theo nội dung thật — không đặt mù từ tên file.

### Quy trình

1. **Mặc định — giữ tỷ lệ gốc**: chỉ set MỘT chiều, chiều kia tự suy ra:

```
add deck.pptx '/slide[2]' --type picture --prop src=anh.png --prop x=2cm --prop y=3cm --prop width=10cm
```

2. **Cần khớp khung cố định** (hero 16:9, ô vuông...): đo tỷ lệ gốc trước — thêm ảnh với `width` rồi `get` đọc `height` trả về (đã kiểm chứng: ảnh 640×360 set `width=400pt` → `height` tự ra đúng `225pt`) — sau đó **tính toán** phần trăm crop mỗi cạnh. Với `picture`: dùng `crop=` theo phần trăm (1 giá trị = đều 4 cạnh; 2 giá trị = dọc,ngang; 4 giá trị = trái,trên,phải,dưới — ví dụ crop ngang mỗi bên 21.875%: `crop=0,21.875`). **Lưu ý**: `srcRect`/`fillRect` KHÔNG nhận trên `picture` — chỉ dành cho shape dùng fill `image=`. Không bao giờ đoán số crop bằng mắt.
3. **Chọn cách xử lý theo loại ảnh**:
   - **Photo** (ảnh chụp) → size theo COVER khung (crop cạnh), không viền.
   - **Screenshot / sơ đồ / logo / ảnh có chữ** → size theo FIT, **không crop mất nội dung**; ảnh trong suốt đặt trên một fill nền tương phản (thêm shape màu đằng sau), không để trôi nổi trên nền trắng.
   - Ảnh quý (logo, sơ đồ chi tiết) → letterbox: đặt trong shape nền cùng tông, hoặc đặt giữa nền — không crop.
4. **Chữ trên ảnh**: không đặt trực tiếp lên ảnh busy. Đặt trên card, hoặc phủ **scrim**: shape tối `fill=0B1120` + `opacity=0.5-0.6` giữa ảnh và chữ (hoặc gradient từ mép chữ).
5. **Guardrail chống mờ**: kiểm tra `fileSize` (và kích thước thật nếu biết) trước khi cho ảnh làm hero full-slide; ảnh nhỏ chỉ làm accent/icon. Không đặt `compressionState` thấp (email/screen) cho deck trình chiếu.
6. Ảnh nền có chữ đè: giảm chói bằng `brightness=-20` / `contrast=` nhẹ — không re-encode ảnh.
7. **Alt text**: ảnh có nghĩa đều cần `alt=`; verify trước bàn giao: `query deck.pptx 'picture:no-alt'` phải trả về rỗng.
8. Không stretch (méo tỷ lệ). Ưu tiên ảnh user cung cấp; không tự vẽ art hay dùng emoji trừ khi được yêu cầu.

### Ví dụ crop tính toán (đã kiểm chứng)

Ảnh nguồn 640×360 (16:9) cần vào khung vuông:

```
# crop ngang mỗi bên = (1 − 360/640) / 2 = 0.21875 → 21.875%
add deck.pptx '/slide[N]' --type picture --prop src=anh.png \
  --prop x=20cm --prop y=5cm --prop width=8cm --prop height=8cm --prop crop=0,21.875
```
