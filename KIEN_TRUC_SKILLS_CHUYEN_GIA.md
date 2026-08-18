# Kiến trúc bộ skill DOCX của chuyên gia — mô tả toàn bộ

*Tài liệu này tự chứa: đọc hết là nắm được toàn bộ thiết kế của bộ skill này, không cần mở file
mã nguồn nào.*

*Một giới hạn phải nói trước: **bộ skill này chưa được chạy thử lần nào** trong quá trình khảo
sát. Mọi mô tả dưới đây là kết quả đọc mã và đọc tài liệu, không phải quan sát hành vi thật. Ở
đâu tôi nêu nhận định về điểm mạnh/điểm yếu, tôi nói rõ đó là suy luận từ cấu trúc.*

---

## 1. Bộ này gồm bốn skill, không phải một

| Skill | Vai trò | Quy mô |
|---|---|---:|
| **Viết chuyên đề theo thuyết minh** | Nhận thuyết minh đề tài + template, nghiên cứu, viết, dựng DOCX | ~470 dòng + 5 tài liệu tham chiếu + 9 mẫu + 3 script Python |
| **Viết chuyên đề theo chủ đề** | Nhận **một chủ đề**, tự xác định phạm vi, tìm nguồn, viết, xuất DOCX 20–25 trang | ~1.450 dòng |
| **Dựng sơ đồ khoa học** | Chuyển mô tả nội dung thành sơ đồ vector có QA | vừa |
| **Quản tuyển hình từ nguồn** | Trích hình từ bài báo/PDF, kiểm tra bản quyền, tạo attribution | vừa |

Hai skill đầu là hai *đường ống hoàn chỉnh* độc lập. Hai skill sau là *dịch vụ* mà đường ống gọi
tới. Đây là điểm kiến trúc đáng chú ý nhất của bộ này và tôi sẽ quay lại ở mục 5.

---

## 2. Bài toán họ giải — khác hẳn bài toán hai skill của dự án

```
        BỘ CỦA CHUYÊN GIA                      HAI SKILL CỦA DỰ ÁN
        ─────────────────                      ────────────────────
   thuyết minh.docx ─┐                         (nội dung đã có sẵn)
                     ├─► nghiên cứu                nội dung.md ─┐
   template.docx ────┘    viết nội dung                         ├─► giữ hình thức ─► kết quả
                          dựng DOCX             template.docx ──┘
                          kiểm định
```

Trục của họ là **truy vết yêu cầu → nội dung khoa học**. Trục của dự án là **template →
hình thức**. Bài toán của họ **bao trùm** bài toán của dự án ở tầng trên, và **nông hơn hẳn** ở
tầng dưới.

Chỗ hai trục cắt nhau là bước dựng DOCX — và đó cũng là chỗ duy nhất hai bên thực sự bất đồng.

---

## 3. Skill chính: viết chuyên đề từ thuyết minh đề tài

### 3.1. Hợp đồng đầu vào

Skill **từ chối chạy** nếu thiếu một trong hai đầu vào:

| Đầu vào | Là nguồn chuẩn cho |
|---|---|
| Thuyết minh đề tài | tên đề tài, sản phẩm, mục tiêu, nội dung/công việc, yêu cầu chất lượng, tiến độ |
| Template chuyên đề | cấu trúc trình bày, style, đánh số, header/footer, khổ giấy, lề, mục lục |

Kèm một **thang ưu tiên xử lý xung đột bốn bậc**: yêu cầu mới nhất của người dùng > thuyết minh >
template > thông lệ học thuật. Và một quy tắc đáng chú ý về kỷ luật hội thoại: khi thuyết minh
chứa nhiều chuyên đề, chỉ được hỏi **đúng một câu** để chốt.

Luật số một: **không sao chép nội dung chuyên môn của template**, chỉ kế thừa hình thức và logic
cấu trúc.

### 3.2. Đầu ra: không phải một file mà một thư mục 15 hiện vật

Đặc tả dự án, thuyết minh đã trích, cấu trúc thuyết minh dạng máy đọc, template đã trích, cấu
trúc template, báo cáo định dạng template, ma trận yêu cầu, dàn ý, danh mục bằng chứng, kế hoạch
phân việc, thư mục giao việc, bản thảo Markdown, file DOCX, báo cáo kiểm định tự động, báo cáo
chất lượng thủ công — cộng ba hồ sơ chỉ bật khi có điều kiện.

Triết lý này **trùng khớp** với triết lý sổ bằng chứng của dự án: *mọi bước ghi ra file, bước sau
đọc file chứ không đọc trí nhớ*. Hai bên đi từ hai hướng khác nhau và tới cùng một chỗ.

### 3.3. Tám pha, mỗi pha có "cổng thoát"

1. **Kiểm kê** — chạy trình trích xuất trên *cả hai* file, ra văn bản + JSON + báo cáo.
2. **Khoá đúng sản phẩm** — tìm đúng hàng chuyên đề trong bảng sản phẩm KH&CN, lập ma trận yêu
   cầu có **locator truy lại được** trong bản trích xuất.
3. **Phân tích template** — đọc cấu trúc và định dạng, **không chép nội dung**.
4. **Đặc tả và dàn ý** — dàn ý tới cấp ba, mỗi mục ghi rõ mục đích, yêu cầu đáp ứng, nguồn,
   ngân sách từ, bảng/hình cần tạo, gói công việc sở hữu.
5. **Bằng chứng** — nhiều subagent nghiên cứu song song, agent chính hợp nhất.
6. **Viết** — mỗi subagent viết phần được giao vào file riêng, agent chính hợp nhất.
7. **Dựng DOCX** — chi tiết ở mục 3.5.
8. **Kiểm định** — trình kiểm định tự động + trích ngược tài liệu ra so lại + sáu cổng thủ công.

Mỗi pha kết thúc bằng một **cổng thoát viết thành câu kiểm được** — ví dụ pha 2 chỉ được coi là
xong khi "một sản phẩm chuyên đề duy nhất đã được khoá; mọi yêu cầu có lớp phạm vi và gói sở
hữu; không có yêu cầu cục bộ nào bị truyền sang phần không liên quan".

### 3.4. Bốn cơ chế đáng học

#### (a) Phân lớp phạm vi yêu cầu — cơ chế tôi đánh giá cao nhất trong cả bộ

Mỗi yêu cầu **bắt buộc** thuộc đúng một trong bốn lớp:

| Lớp | Nghĩa | Truyền cho subagent thế nào |
|---|---|---|
| **Toàn cục** | tiếng Việt, không bịa nguồn, bảo vệ thông tin, đúng phạm vi sản phẩm | mọi gói |
| **Cục bộ** | chỉ một chương/mục/bảng/câu hỏi | chỉ gói sở hữu phần đó |
| **Liên phần có giới hạn** | nhất quán ở một số phần xác định | liệt kê chính xác các phần |
| **Sản phẩm/pha** | định dạng, DOCX, kiểm định, hồ sơ hành chính | chỉ gói kỹ thuật tương ứng |

Kèm hai lệnh cấm rõ ràng: *không được nâng một yêu cầu cục bộ thành toàn cục chỉ vì nó quan
trọng*, và **cấm** lời nhắc kiểu "hãy tuân thủ toàn bộ ma trận yêu cầu" cho mọi subagent.

Đây là một lời giải cho **rò rỉ ngữ cảnh** — căn bệnh mà bất kỳ hệ nhiều tác nhân nào cũng mắc:
nhồi toàn bộ yêu cầu vào mọi lời nhắc, khiến gói viết chương 1 bị đánh trượt vì không chứng minh
được một yêu cầu thuộc chương 4. Hệ quả trực tiếp là **hai tầng kiểm tra**: kiểm cục bộ theo
đúng hợp đồng của gói, rồi kiểm tích hợp chỉ rà các yêu cầu toàn cục và liên phần.

Kèm quy tắc **quyền sở hữu tệp**: không hai subagent nào được sửa cùng một file; subagent chỉ
ghi vào thư mục nháp của mình, agent chính mới hợp nhất. Đây cùng một ý tưởng với luật "file duy
nhất do người viết" của dự án — giảm số điểm mà một tác nhân được phép ghi.

#### (b) Cổng bằng chứng — tách "kỹ thuật đạt" khỏi "nội dung sẵn sàng"

Câu quan trọng nhất trong cả bộ skill này:

> *Trình kiểm định DOCX báo đạt chỉ xác nhận kỹ thuật tệp, không thay thế các cổng nội dung.*

Cụ thể hoá: nếu công việc đòi "lựa chọn mô hình phù hợp với đặc thù đơn vị" mà chưa có Báo cáo
khảo sát thực tế, skill **không được** kết luận "đã lựa chọn". Nó chỉ được ra một **bản dự thảo
đề xuất**, ghi rõ chưa hoàn thành, và bị **cấm dùng trình kiểm định kỹ thuật để che thiếu hụt nội
dung**. Bảy nhóm bằng chứng thực tiễn bắt buộc được liệt kê thành danh mục với trạng thái
đủ/thiếu.

Đây chính xác là bài học của dự án — *mọi cổng cấu trúc đều xanh trong khi toàn bộ hình thức đã
bị làm phẳng* — nhưng chiếu lên trục nội dung thay vì trục hình thức. Hai bên gặp nhau ở cùng
một nỗi sợ: **một hệ đo sai thứ vẫn báo xanh.**

#### (c) Cổng giọng văn công bố — và nó *có răng*

Có hẳn một mục cấm đưa ngôn ngữ điều phối nội bộ vào thân tài liệu: "Trạng thái bằng chứng",
"sẵn sàng nghiệm thu", số hiệu "Nội dung 2", "Công việc 2.1", mốc thời gian "T0+1". Kèm một cổng
chống tài liệu-dạng-danh-sách: mỗi bảng trong thân bài phải trả lời một câu hỏi phân tích, và sau
bảng phải có đoạn giải thích phát hiện.

Điểm mấu chốt: **phần lớn luật này không dừng ở văn xuôi.** Trình kiểm định mang một bảng mười
mẫu nhận dạng "ngôn ngữ meta" chạy trên chính văn bản đã trích ngược *từ file DOCX đã giao* — kể
cả mẫu bắt số hiệu "Nội dung/Công việc". Đây là **cưỡng chế**, không phải khuyến nghị.

#### (d) Hồ sơ kích hoạt có điều kiện

Hai hồ sơ chuyên biệt chỉ bật khi gặp điều kiện, thay vì luôn nằm trong ngữ cảnh:

- **Hồ sơ mô hình tri thức/kiến trúc** — bật khi tên sản phẩm nhắc tới các cụm từ tương ứng;
  thêm năm cổng nội dung và tám gói subagent bắt buộc.
- **Hồ sơ bằng chứng mã nguồn** — bật khi dự án có thư mục mã nguồn, với **hai chế độ**:
  *chỉ-làm-bối-cảnh* (mặc định — đọc mã để hiểu ngữ cảnh, **cấm** đưa công nghệ/đường dẫn/URL
  vào tài liệu) và *kiểm toán triển khai* (chỉ khi người dùng yêu cầu rõ). Kèm năm trạng thái
  bằng chứng phân biệt "giao diện đã có" / "đã thấy điểm tích hợp" / "chỉ khai báo" / "không tìm
  thấy" / "không thể xác minh", và luật cấm suy ra máy chủ từ một lời gọi HTTP.

Cơ chế **"mặc định an toàn, nâng cấp phải có yêu cầu rõ"** là một mẫu thiết kế tốt mà dự án
không có.

### 3.5. Tầng công cụ và một mâu thuẫn nội bộ

Bộ này có ba script Python:

| Script | Vai trò | Còn dùng? |
|---|---|---|
| Trích xuất DOCX | rút văn bản, tiêu đề, bảng, phân đoạn, thống kê định dạng | **có** |
| Dựng DOCX từ Markdown | ~850 dòng, dựng tài liệu trên chính gói OOXML của template | **KHÔNG** |
| Kiểm định DOCX | ~676 dòng, kiểm tra file đã giao | **có** |

**Điểm hội tụ đáng chú ý nhất giữa hai đội:** pha dựng DOCX của họ ghi thẳng *"không chạy script
dựng DOCX, không dùng Python để sinh DOCX"* — nghĩa là 850 dòng renderer Python của chính họ đã
bị khai tử, đúng như hơn 1.200 dòng Python/Bash của dự án. Hai đội, hai bài toán, cùng một kết
luận về công cụ. Đây là bằng chứng ngoại vi mạnh nhất cho quyết định kiến trúc của dự án.

Cách dựng của họ: tạo file đầu ra bằng cách **hợp nhất từ chính template** (giữ gói mẫu làm nền
thay vì tạo file trắng) → xoá thân template theo thứ tự **ngược từ cuối lên** → giữ nguyên style,
đánh số, theme, header/footer và các đoạn mang dấu ngắt phân đoạn → gom từ ba thao tác trở lên
thành một mẻ. Từng bước một trùng khớp với cách làm của dự án.

**Nhưng có một mâu thuẫn nội bộ.** Trình kiểm định vẫn thừa hưởng giả định của renderer đã chết:
ba khẳng định cứng của nó vốn được renderer Python tự động thoả mãn (bật cập nhật trường; caption
phải có trường tham chiếu và trường đánh số; số hình phải bằng số caption), nhưng đường dựng mới
chỉ nói "bật … *nếu* công cụ hỗ trợ". Một luật khuyến nghị đối mặt một cổng cứng là công thức cho
một vòng lặp sửa mò. Và 850 dòng renderer bị cấm gọi **vẫn nằm nguyên trong gói**, kèm tài liệu
tham chiếu vẫn mô tả nó bằng thì hiện tại — một agent đọc tài liệu đó sẽ tin renderer vẫn chạy.

### 3.6. Trình kiểm định — phần mạnh nhất của bộ này

Khoảng 33 điểm phát lỗi trực tiếp, chia bốn nhóm:

1. **Tầng gói** — XML sai cú pháp; tham chiếu namespace chưa khai; phần mồ côi; ID trùng; quan hệ
   trỏ tới phần không tồn tại; khai báo kiểu nội dung thiếu; **file media mồ côi**.
2. **Tầng vệ sinh mẫu** — còn sót phần ẩn (bình luận, chú thích cuối trang, dữ liệu tuỳ biến,
   nhúng, bảng chú giải); **thuộc tính lõi còn tên tác giả của template**; chưa bật cập nhật
   trường.
3. **Tầng cấu trúc** — có trường mục lục; đủ tiêu đề bắt buộc; tiêu đề đặc biệt đã tắt đánh số;
   tối thiểu hai chương; chương bắt đầu ở trang mới; tiêu đề không nhảy cấp; còn ký hiệu chỗ
   trống; **số từ nằm trong ±15% mục tiêu**; đoạn dài lặp nguyên văn.
4. **Tầng bám mẫu và hình ảnh** — cây style và bảng đánh số **giống hệt** template sau khi chuẩn
   hoá XML; **chữ ký phân đoạn khớp tuyệt đối**; số hình bằng số trường đánh số hình; hình vượt
   quá vùng in; hình bị cắt.

Cộng thêm hai bộ kiểm **nội dung** mà dự án hoàn toàn không có: khoảng 38 mẫu bắt lẫn tiếng Anh,
và một bộ đếm liên từ tiếng Anh để phát hiện câu chưa Việt hoá.

---

## 4. Skill thứ hai: viết chuyên đề chỉ từ một chủ đề

Đầu vào bắt buộc chỉ **một trường**: chủ đề. Đầu ra là chuyên đề 20–25 trang A4, chuẩn trích dẫn
APA 7, tối thiểu 20 tài liệu tham khảo **đã được kiểm chứng**.

Mười hai giai đoạn: kiểm tra môi trường → xác định phạm vi → tìm tài liệu → kiểm chứng và sàng
lọc nguồn → tạo ma trận bằng chứng → hoàn thiện dàn ý → viết bản thảo → điều phối hình và bảng →
tạo DOCX → kiểm tra trích dẫn → kiểm tra nội dung → render và kiểm tra trực quan.

Bố cục chuẩn được quy định cứng: mở đầu, cơ sở lý luận, tổng quan tình hình nghiên cứu, phân tích
chuyên sâu, khung đề xuất, kết luận — kèm **phân bổ dung lượng** cho từng phần.

Điểm đáng chú ý: giai đoạn 0 kiểm tra môi trường và **dựng sẵn cây thư mục làm việc** trước khi
làm bất cứ việc gì, và mọi hiện vật trung gian (danh sách nguồn ứng viên, nguồn đã xác minh, ma
trận bằng chứng, nhật ký tìm kiếm) đều là file có tên cố định.

---

## 5. Điểm kiến trúc hay nhất: hợp đồng giữa các skill

Đây là thứ dự án nên học nhất, và nó nằm ở chỗ skill chính gọi hai skill dịch vụ.

**Không được tự làm thay.** Trước khi tạo bất kỳ sơ đồ dạng node–mũi tên nào, skill chính **bắt
buộc** nạp skill dựng sơ đồ, và bị **cấm** tự vẽ bằng thư viện đồ hoạ thông thường. Tương tự,
trước khi sao chép hay phỏng theo một hình từ bài báo, bắt buộc nạp skill quản tuyển hình.

**Hợp đồng là một thư mục hiện vật, không phải một lời hứa.** Skill chính chỉ được chèn hình khi
thư mục kết quả có **đủ** danh sách file quy định: bản tóm tắt yêu cầu, file yêu cầu dạng cấu
trúc, manifest, file nguồn có thể sửa lại, ảnh vector, ảnh raster, caption, ghi chú nguồn, và
một file QA.

**Và file QA phải ghi trạng thái đạt.** Nếu là "hỏng" hoặc "bị chặn" thì không được chèn, phải
sửa rồi gọi lại. Với hình lấy từ nguồn, còn phải đạt thêm trạng thái **quyền tái sử dụng**, và
tuyệt đối không chèn hình có trạng thái "cần rà soát" hoặc thiếu bằng chứng giấy phép.

**Trạng thái bị chặn có tên riêng.** Nếu skill dịch vụ không khả dụng, skill chính phải ghi một
mã trạng thái cụ thể, **không được** thay thế bằng cách tự vẽ, và **không được** coi yêu cầu là
đã hoàn thành.

So sánh: hai skill của dự án cũng có hợp đồng (bản đồ vai trò), và hợp đồng đó **mạnh hơn** vì
mang mã băm và được thi hành bằng máy. Nhưng dự án **thiếu** hai thứ của họ: một *trạng thái đạt/
không đạt* rõ ràng gắn vào hiện vật bàn giao, và một *mã trạng thái bị chặn* có tên khi tầng dưới
không chạy được.

---

## 6. So sánh trung thực với hai skill của dự án

### Họ có mà dự án không có

1. **Toàn bộ tầng nội dung.** Nghiên cứu, kiểm chứng nguồn, ma trận bằng chứng, kiểm tra trích
   dẫn, kiểm tra lẫn ngôn ngữ, ngân sách độ dài. Dự án không có gì ở tầng này vì nội dung là đầu
   vào.
2. **Điều phối nhiều tác nhân** với phân lớp phạm vi và hợp đồng gói công việc.
3. **Một số kiểm tra vệ sinh gói** mà dự án đã học và nhập về: phần ẩn rò từ template, thuộc tính
   tác giả, chữ ký phân đoạn, kế toán caption, hình vượt vùng in.
4. **Kiến trúc nhiều skill phối hợp** với hợp đồng hiện vật + QA.

### Dự án có mà họ không có — tất cả cùng một họ

1. **Đo thay vì nhớ.** Tập font hợp lệ, tập thuộc tính gom cụm, từ vựng ghi được — tất cả đo tại
   chỗ mỗi lần chạy. Bảng 38 mẫu tiếng Anh của họ là ví dụ ngược: một danh sách đóng viết tay,
   chỉ bắt được đúng những gì tác giả đã từng thấy.
2. **Biên dịch thay vì chép tay, có đóng dấu.** Không hiện vật nào của họ có tính chất này — 15
   file Markdown đều do agent tự khai và tự đọc lại, không mã băm, không đối chiếu chéo bằng số.
   Một ma trận yêu cầu bịa ra sẽ trôi qua mọi cổng.
3. **Tính toán, đừng hỏi.** Phán quyết của dự án là phép đếm; bộ của họ có nhiều danh sách để
   agent tự chọn hơn (đủ/thiếu, năm trạng thái bằng chứng, hai chế độ mã nguồn), không cái nào
   được tính ra từ dữ liệu.
4. **Khái niệm vai trò và phát hiện làm phẳng.** Hoàn toàn không có bên họ — và đây là điểm mù
   thật sự của họ, xem mục 7.
5. **Tầng thị giác và khai báo trung thực.** Ảnh chụp trang mỗi lần dựng, kèm bắt buộc khai đã
   nhìn hay chưa nhìn.
6. **Bằng chứng thực nghiệm về chính skill.** Nhiều lần chạy thật với nhiều mô hình, nhiều lượt
   tiêm lỗi. Bộ của họ có đúng một fixture mẫu.

### Một xung đột thiết kế thật

Họ chọn công cụ thao tác OOXML làm **bộ ghi**; dự án chọn nó làm bộ ghi nhưng dùng bộ đọc
Markdown trưởng thành để **đọc**. Điều kiện phân định:

- Tài liệu **có công thức toán** ⇒ cách của dự án. Đo được: dựng công thức bằng công cụ OOXML
  cho ra LaTeX thô ở 6 trên 6 file.
- Yêu cầu **cây style không được đổi một byte** (nghiệm thu soi gói OOXML) ⇒ cách của họ, chấp
  nhận trả giá bằng công sức dựng từng khối.
- Còn lại ⇒ cách của dự án, vì chi phí mỗi tài liệu thấp hơn một bậc độ lớn.

---

## 7. Ba điểm yếu, đọc bằng đúng tiêu chuẩn dự án đang dùng

**(a) Không có tầng phát hiện định dạng trực tiếp.** Chiến lược "giữ nguyên gói OOXML" khiến họ
*miễn nhiễm* với lỗi làm phẳng khi template dùng style thật. Nhưng họ **mù** với câu hỏi ngược
lại: nội dung mới phải mang định dạng trực tiếp nào để trông giống mẫu? Không có bước gom cụm,
không có khái niệm vai trò, và cây style bị khoá bằng so sánh giống-hệt — nên **mọi style mới đều
là lỗi**. Với template kiểu "3293 trên 3302 đoạn nằm trên một style", họ chỉ còn một đường: dựng
thủ công từng đoạn bằng định dạng trực tiếp, không có hiện vật nào ghi lại quyết định đó.

**(b) Không có cơ chế nào chống chính agent.** Toàn bộ hiện vật là Markdown do agent tự khai và
tự đọc lại. Cổng duy nhất đọc được bằng máy là trình kiểm định DOCX, mà nó không biết ma trận
yêu cầu tồn tại. Dự án đã đo được rằng đúng loại hồ sơ này **bị mô hình viết tay thay vì biên
dịch ở 2 trên 2 lần chạy**.

**(c) Tỷ trọng văn xuôi khuyến nghị rất cao.** Bảng đối chiếu nhanh:

| Nhóm luật | Có kiểm tra bằng máy? |
|---|---|
| Tiếng Việt, giọng văn công bố, ký hiệu chỗ trống | **có** — mẫu nhận dạng trong trình kiểm định |
| Bám mẫu: style, đánh số, phân đoạn, caption, hình | **có** — trình kiểm định |
| Phân lớp phạm vi, hợp đồng gói, quyền sở hữu tệp | không — chỉ văn xuôi và mẫu rỗng |
| Cổng bằng chứng lựa chọn, bảy nhóm bằng chứng | không — danh mục tự khai |
| Năm cổng của hồ sơ mô hình tri thức | không — tự khai |
| Hai chế độ mã nguồn, năm trạng thái bằng chứng | không — tự khai |

Nghĩa là: **tầng hình thức được cưỡng chế tốt, còn tầng nội dung — vốn là giá trị chính của bộ
skill này — gần như hoàn toàn dựa vào thiện chí của agent.**

---

## 8. Kết luận

**Hai bên không giải cùng một bài toán, và có thể ghép lại thay vì phải chọn một.** Sáu pha đầu
của họ sinh ra một bản thảo Markdown — đó chính là đầu vào mà skill dựng tài liệu của dự án cần.
Hai pha cuối của họ có thể thay bằng hai skill của dự án.

Được: nội dung có truy vết đầy đủ, cộng hình thức có bản đồ vai trò và bộ 21 cổng đã được tiêm
lỗi kiểm chứng.

Mất: ba kiểm tra bám-mẫu-tuyệt-đối của họ (đổi lấy cổng xuất xứ font của dự án), và phải dịch quy
ước Markdown của hai bên về một mối — hai bên khác nhau ở đúng một chỗ đáng kể là cách đặt caption
cho bảng và hình.

Điều đáng nói cuối cùng: **hai đội độc lập, hai bài toán khác nhau, và ba kết luận trùng nhau** —
bỏ Python để thao tác DOCX; hỏi công cụ thay vì đoán lược đồ; và "trình kiểm định báo đạt ≠ tài
liệu đúng". Hội tụ độc lập là bằng chứng mạnh hơn bất kỳ lập luận nào.
