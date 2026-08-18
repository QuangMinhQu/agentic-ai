# Kiến trúc hai skill DOCX — mô tả toàn bộ

*Tài liệu này tự chứa: đọc hết là nắm được toàn bộ thiết kế, không cần mở file mã nguồn nào.
Mọi con số trong đây là số đo thật trên ba đến bốn template khác nhau, không phải ước lượng.*

---

## 1. Bài toán

Người dùng có sẵn **nội dung** (một file Markdown) và một **template Word** (`.docx`). Việc cần
làm là đưa nội dung vào template sao cho tài liệu ra đúng hình thức của template — đúng font,
cỡ chữ, giãn dòng, thụt lề, khổ giấy, header/footer, đánh số, mục lục.

Nghe đơn giản, nhưng có một cái bẫy làm hỏng gần như mọi cách làm ngây thơ:

> **Rất nhiều template Word không giữ hình thức của nó trong "style".**

Word cho phép hai cách định dạng một đoạn văn: gán cho nó một **style có tên** (`Heading 1`,
`Normal`…), hoặc **định dạng trực tiếp** từng đoạn (bôi đen rồi chỉnh cỡ chữ). Người soạn thảo
thật hầu như luôn dùng cách thứ hai. Kết quả đo được trên các template thật của dự án:

| Template | Tổng số đoạn | Số đoạn nằm trên style `Normal` | Số style thực sự được dùng |
|---|---:|---:|---:|
| Bài báo khoa học | 271 | 67 mang chữ thật | 8 |
| Báo cáo chuyên đề | 86 | 8 mang chữ thật | 4 |
| Văn bản pháp quy | **3302** | **3293** | **2** |

Template thứ ba là ca cực đoan: gần như **toàn bộ** tài liệu nằm trên một style duy nhất, và
toàn bộ diện mạo của nó — tiêu đề chương, tên điều, khoản, điểm — sống trong định dạng trực
tiếp. Nó không dùng một style heading nào.

Hệ quả: mọi công cụ chuyển đổi hoạt động theo cơ chế "chép style từ template sang" đều tạo ra
một tài liệu **đúng cấu trúc nhưng bị làm phẳng hoàn toàn** — mọi đoạn cùng một cỡ chữ, không
còn phân cấp thị giác. Và điều nguy hiểm nhất: **không có gì báo lỗi**, vì xét về mặt kỹ thuật
không có gì hỏng cả.

Đây là lý do tồn tại của cả hai skill.

---

## 2. Ý tưởng trung tâm: khái niệm "vai trò" (role)

Nếu hình thức không nằm trong style, phải đi tìm nó ở nơi nó thật sự nằm. Định nghĩa được dùng
là một định nghĩa **không có gì để chọn**:

> Một **vai trò** là một tập hợp lớn nhất các đoạn văn có **bản ghi thuộc tính định dạng trực
> tiếp** giống hệt nhau.

"Trực tiếp" nghĩa là do chính đoạn đó đặt ra, không phải thừa kế từ style. Công cụ đo phân biệt
được hai loại này, nên tập thuộc tính đem ra so sánh **là thứ template tự chọn ghi đè** — là dữ
liệu, không phải một quyết định của người thiết kế skill.

Chi tiết này quan trọng hơn vẻ ngoài. Một phiên bản trước từng gom nhóm theo một bộ ba thuộc
tính chọn sẵn (cỡ chữ, đậm, nghiêng). Trên ba template, nó ép 39/27/11 định dạng khác biệt
xuống còn 6/7/4 — gộp mất đúng những trục mang ý nghĩa.

Sau khi gom nhóm, máy đưa ra một bảng xếp hạng kiểu:

```
#5  (a7c2)   8 đoạn   [body]
     thụt lề treo 28.1pt, cỡ 13pt, giãn dòng 1.3
       | [1] Kidney Disease: Improving Global Outcomes (KDIGO)...
       | [2] Seymour C. W., Liu V. X., ...

#6  (3f81)   6 đoạn   [body]
     căn giữa, nghiêng, cỡ 13pt
       | Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ...
```

Bản ghi thuộc tính **chứng minh cụm này tồn tại**. Nhưng chỉ có **văn bản mẫu** mới cho biết
cụm thứ nhất là *danh mục tài liệu tham khảo* và cụm thứ hai là *dòng đơn vị công tác*. Đó là
phán đoán, và đó là phần con người (hoặc AI) phải làm.

**Đây là ranh giới thiết kế quan trọng nhất của cả hệ thống:**

> **Máy đo — con người đặt tên — cổng kiểm chứng.**

---

## 3. Vì sao lại là hai skill

| Skill | Nhiệm vụ | Tần suất |
|---|---|---|
| **Phân tích template** | Đo template, sinh ra một *bản kế hoạch* | Một lần cho mỗi template |
| **Dựng tài liệu** | Thi hành bản kế hoạch, rồi tự kiểm tra kết quả | Nhiều lần, mỗi lần một nội dung |

Bản kế hoạch (gọi là *bản đồ vai trò*) là một hiện vật có vòng đời riêng: nó được biên dịch, được
đóng dấu, và được kiểm tra ở mỗi lần dựng. Gộp hai skill làm một sẽ phải suy diễn lại kế hoạch
mỗi lần chạy và mất đi đúng thứ khiến kế hoạch có thể kiểm toán được.

Hai skill chỉ gặp nhau ở **ba file**, không có gì khác.

---

## 4. Skill thứ nhất — Phân tích template

Toàn bộ skill chạy bằng **ba câu lệnh**, mỗi câu chỉ nhận đường dẫn template.

### Bước A — Đo (một lệnh, năm phép đo)

Một lệnh duy nhất thực hiện năm việc và ghi tất cả xuống một thư mục *sổ bằng chứng*:

1. **Khảo sát** — template *định nghĩa* bao nhiêu style, *dùng* bao nhiêu. Hai con số này thường
   chênh nhau kinh khủng: một template Word thật định nghĩa 680 style và dùng 13.

2. **Kiểm toán font** — style nào đang "nhiễm độc", tức là bản thân định nghĩa của nó khai một
   font mà template không hề dùng ở đâu. Bất kỳ nội dung nào rơi vào style đó sẽ âm thầm mang
   font lạ. Tập font hợp lệ được **đo từ chính cách dùng của template**, không phải một danh
   sách ai đó tự nghĩ ra.

3. **Phán quyết độ trung thực** — định nghĩa style của template có nói thật không? Đây là một
   phép **đếm**, không phải một nhận định: với mỗi style đang được dùng, có bao nhiêu đoạn của
   chính nó ghi đè một thuộc tính mà style đó khai, với giá trị khác?

   *Lý do phải đếm thay vì hỏi:* khi việc này còn là một danh sách để mô hình AI chọn, **ba mô
   hình khác nhau — kể cả một mô hình hàng đầu — cho ba đáp án khác nhau** trên cùng một
   template.

4. **Vòng thử nghiệm miễn phí** — bản thân template đã chứa nội dung hợp lệ, nên đưa chính nó
   chạy qua đường ống một vòng sẽ kiểm tra được bản hợp đồng mà không tốn gì. Cái gì sống sót
   thì an toàn; cái gì template hiển thị mà không sống sót thì đang nằm ở định dạng trực tiếp.

5. **Gom cụm vai trò** — như mô tả ở mục 2.

Có một chi tiết đắt giá ở bước này. Công cụ đo *không* tự động gộp một số thuộc tính ký tự từ
các "đoạn chạy" (run) lên cấp đoạn văn — cụ thể là thuộc tính **IN HOA TOÀN BỘ**. Hệ quả đo được:
một template có tiêu đề IN HOA vào bảng cụm với ô "in hoa" **để trống**, không vai trò nào khai
báo được nó, và tài liệu giao ra có tiêu đề chữ thường — **trong khi toàn bộ cổng kiểm tra đều
xanh**. Nay hệ thống tự gộp lên, và chỉ gộp khi *mọi* run trong đoạn đồng ý (run bất đồng là
định dạng nội tuyến của nội dung, không phải vai trò của đoạn).

### Bước B — Chọn (file duy nhất viết bằng tay)

Đây là **file duy nhất trong cả hai skill do con người/AI viết**. Nó ghi:

- Cụm số mấy là vai trò gì, đặt tên là gì.
- **Bộ chọn** (selector) của vai trò đó — dựa vào *hình dạng cấu trúc* nào để nhận ra nó trong
  nội dung tương lai.
- Một dòng lý do cho **mỗi cụm bị bỏ qua**.

Bộ chọn có sáu tiêu chí, cố ý ít: loại khối, cấp tiêu đề, thứ tự, mẫu chữ, thuộc mục nào, đứng
sau vai trò nào. Chúng phải viết nhanh được và thi hành xác định được; một ngôn ngữ truy vấn
tổng quát sẽ không đạt cả hai.

**Luật quan trọng nhất ở bước này:** bản đồ phục vụ **template**, không phục vụ tài liệu đang có
trước mặt. "File nội dung này không cần vai trò đó" **không bao giờ** là một lý do hợp lệ để bỏ
qua — vì bản đồ sẽ được dùng lại cho nội dung khác.

**Luật thứ hai:** bộ chọn phải bắt vào *hình dạng*, không bắt vào chữ của chính template. Một
lần đo cho thấy bốn bộ chọn chép từ template khớp 1, 1, 2, 1 khối của template và **0, 0, 0, 0**
khối của một tài liệu thật.

### Bước C — Biên dịch, đóng dấu, chạy thử, kiểm tra

Lệnh này làm chín việc, và là phần phức tạp nhất của cả hệ thống:

1. **Dò hỏi công cụ ghi** xem nó thật sự viết được thuộc tính nào lên một style. Nó tạo một tài
   liệu nháp, một style nháp, thử đặt từng thuộc tính với đúng giá trị template đã đo, giữ lại
   cái nào dính. *Hỏi bằng cách làm chứ không đọc tài liệu hướng dẫn*, vì tài liệu hướng dẫn đã
   được đo là sai theo **cả hai chiều**: có thuộc tính chạy được mà không hề được ghi trong tài
   liệu, và có thuộc tính được ghi tên nhưng bị từ chối thẳng.

2. **Chép hình học từ bản ghi cụm.** Con người đặt tên cụm; máy chép số. Một con số không thể
   trôi giữa bước đo và bản đồ.

3. **Từ chối những lựa chọn không thể chạy được**, mỗi lời từ chối gắn với một phép đo thật.
   Ví dụ: một vai trò trỏ vào **style mặc định** của tài liệu là một thao tác vô nghĩa — mọi đoạn
   vốn đã mang style đó — nhưng trước đây nó vẫn được chấp nhận, và một mô hình đã tạo ra một
   bản đồ 2 vai trò / **0 style**, tức là một bản đồ không làm gì cả, mà máy vẫn báo "OK".

4. **Chạy thử bằng chính bộ khớp của skill dựng tài liệu** — không phải một bản sao của nó — trên
   hai kho ngữ liệu: vòng thử của template, và nội dung thật nếu có.

5. **Đối chiếu hai kho ngữ liệu.** Một bộ chọn chép từ template sẽ khớp template theo định nghĩa
   và không bao giờ khớp nội dung thật. Chỉ phép **tương phản** giữa hai kho mới phát hiện được.

6. **In ra *văn bản* mà mỗi vai trò đã bắt được**, ở cả hai kho ngữ liệu. Đây là vòng phản hồi
   quan trọng nhất của cả hệ thống, và nó suýt không tồn tại. Trước đó máy chỉ in ra **số đếm** —
   và một bản đồ đem style tiêu đề gán cho *dòng tác giả đầu tiên* đọc lên y hệt một bản đồ đúng,
   biên dịch sạch, qua toàn bộ cổng kiểm tra. Một dòng văn bản là đủ để thấy ngay:

   ```
   VAI TRÒ  title
        template  #13  Tiêu đề  Mục lục
        nội dung  #2   Đoạn     Trần Hoàng Long: 11247401@st.neu.edu.vn
   ```

7. **Đánh dấu vai trò nào mà kho ngữ liệu template không thể xác minh** — cụ thể là vai trò có bộ
   chọn không chạm tới đúng cụm mà hình học của nó được đo từ đó.

8. **Đóng dấu bản đồ** bằng mã băm của chính script biên dịch, mã băm của nội dung bản đồ, và cờ
   ghi bản đồ này đã từng được đối chiếu với nội dung thật hay chưa. Một bản đồ viết tay không có
   dấu; một bản đồ sửa sau khi biên dịch sai mã băm; một script bị chép lại bằng tay không tạo
   ra được mã băm đúng.

   *Lý do:* đo được rằng **2 trên 2 mô hình tự viết tay bản đồ thay vì chạy trình biên dịch**, và
   cả hai bản đều chứa những khoá mà trình biên dịch không thể tạo ra.

9. **Thăng cấp** bản nháp thành bản đồ chính thức chỉ sau khi qua hết kiểm tra.

### Bước D — Sinh bản hợp đồng cho người đọc

Một tài liệu Markdown được **sinh ra từ sổ bằng chứng**, và nó **từ chối sinh** nếu có bước nào
chưa chạy. Người vận hành chỉ cung cấp hai thứ: tên các vai trò (đã có trong file chọn) và một
câu về nơi template giữ diện mạo của nó.

Hai mục đáng chú ý trong bản hợp đồng:

- **Độ bao phủ** — bản đồ này đo được bao nhiêu trên tổng số cụm mang chữ thật của template.
  Trước khi có mục này, bảng vai trò hiển thị một dòng gọn gàng "bắt 97 đoạn" trong khi 20 trên
  21 cụm đã bị bỏ qua và dồn hết vào đó.
- **Cột "các đoạn của chính style này có đồng ý không"** đặt ngay cạnh lời khai của style. Trước
  đó bảng chỉ in lời khai `cỡ 18pt`, trong khi sổ ghi rõ *"18pt nhưng 9/11 đoạn nói khác"*, và
  một lần chạy đọc bảng đó đã dựng ra tài liệu có tiêu đề **to hơn template 38%**.

---

## 5. Skill thứ hai — Dựng tài liệu

### Nguyên tắc kỹ thuật cốt lõi

> **Một công cụ đọc, một công cụ khác ghi.**

- **Đọc:** bộ phân tích Markdown trưởng thành nhất hiện có, chuyển nội dung thành cây cú pháp.
- **Ghi:** một công cụ thao tác trực tiếp trên gói OOXML, ghi vào **một bản sao của template**.

Ghi vào bản sao là điều giữ được nguyên vẹn từng byte: phân đoạn trang, đánh số, cây style,
header/footer, theme. Cái giá phải trả là công cụ ghi không dựng được công thức toán cho mọi
lệnh LaTeX — nên những lệnh chỉ mang tính thẩm mỹ bị lược bỏ và **được nêu tên**, còn lệnh lạ
khác sẽ chạm cổng kiểm tra chứ không bị xoá lặng lẽ.

### Trình tự

Tìm bản đồ nằm cạnh template → xoá phần thân của template nhưng **giữ lại mọi đoạn mang dấu ngắt
phân đoạn** → tạo các style vai trò → khớp vai trò với cây cú pháp và ghi lại *từng khối mà mỗi
vai trò đã bắt* → lập kế hoạch thao tác → ghi tất cả trong một mẻ nguyên tử → làm sạch gói (xoá
dữ liệu thừa, xoá tên tác giả của template, bật cập nhật trường) → tự chạy bộ cổng kiểm tra.

### Bốn hành vi không hiển nhiên, cả bốn đều phải trả giá mới biết

- **Style vai trò phải được tạo *trước* khi có nội dung tham chiếu tới nó.** Nếu không, Word phân
  giải tên style thành không có gì và đoạn văn hiển thị ở cỡ chữ thân bài — cấu trúc hoàn hảo,
  hình thức phẳng lỳ.
- **Giãn dòng và quy tắc giãn dòng phải ghi cùng một lệnh, đúng thứ tự.** Ghi riêng cái đầu sẽ
  làm quy tắc bị đổi thành "cố định"; ở giá trị 1.3pt điều đó ép mọi dòng chồng lên nhau.
- **Một thuộc tính bị từ chối không được làm mất toàn bộ style của tài liệu.** Mẻ ghi là nguyên
  tử, nên một giá trị không viết được sẽ cuộn ngược cả nhóm. Nay khi thất bại, hệ thống tạo style
  trần rồi đặt từng thuộc tính một và **nêu tên từng cái bị từ chối**.
- **Công thức hiển thị không được làm tăng bộ đếm đoạn văn.** Công cụ ghi bọc nó trong một đoạn
  riêng nhưng đánh địa chỉ theo một hệ khác; tăng bộ đếm khiến mọi đường dẫn sau đó lệch một
  bậc và 75 trên 273 thao tác bị từ chối — nguyên tử, nên **không có gì được ghi cả**.

### Bộ cổng kiểm tra — 21 cổng

Mỗi cổng là một câu lệnh hoặc một phép đếm, **không bao giờ là một nhận định**, nên hai lần chạy
trên cùng một file cho cùng một kết quả. Nhóm theo thứ được bảo vệ:

| Nhóm | Nội dung |
|---|---|
| **Toàn vẹn gói** | hợp lệ theo lược đồ; khai báo kiểu nội dung khớp gói; không tham chiếu style treo |
| **Trung thành với template** | số phân đoạn; hình học trang từng phân đoạn; từ vựng **và xuất xứ** font; không rò dữ liệu tác giả của template; bật cập nhật trường |
| **Nội dung sống sót** | không còn ký hiệu chỗ trống; không rò LaTeX; mọi tham chiếu ảnh phân giải được; tiêu đề nằm trên style có tên |
| **Bản đồ vai trò** | bản dựng có dùng bản đồ; mọi vai trò đều bắt được khối; bản đồ do trình biên dịch tạo; style vai trò khớp bản đồ; **style vai trò mang đúng thứ template được đo là có** |
| **Trung thực** | ảnh chụp trang để người đọc tự nhìn; đúng phiên bản script đã dựng; **một dòng tổng kết số cổng** |

### Ba cổng đáng nói riêng

**"Style vai trò mang đúng thứ template được đo là có"** là cổng khép lại vòng lặp mà mọi cổng
khác bỏ ngỏ. Tất cả các cổng còn lại đều **tự quy chiếu**: tài liệu được so với bản đồ, bản đồ
được so với trình biên dịch. **Không có gì hỏi xem cái nào trong hai cái đó có khớp template
không.** Một thuộc tính chưa từng được đo sẽ vắng mặt ở mọi khâu và xanh ở mọi khâu: tiêu đề
template IN HOA, tiêu đề đầu ra chữ thường, 18 trên 18 cổng đều đạt.

**"Mọi vai trò trong một bản đồ chưa được xác minh đều bắt được thứ gì đó ở đây"** chỉ chạy khi
dấu đóng trên bản đồ cho biết nó được biên dịch mà **không có** nội dung thật. Với bản đồ đó,
mọi bộ chọn đều chưa xác minh theo chính bản hợp đồng của nó — và **lần dựng này là nội dung thật
đầu tiên chúng từng gặp**. Cổng in ra từng vai trò đã bắt được gì, bằng chữ. Nó không thể nói một
lựa chọn là *sai* — không máy móc nào làm được — và đó chính là lý do nó in chữ ra.

**Dòng tổng kết số cổng** tồn tại vì con số đang bị ước lượng. Đo hai lần trên cùng một bảng 21
dòng, cả hai lần bảng đều đang hiển thị trên màn hình: một báo cáo ghi "15 mục kiểm tra", báo cáo
tiếp theo ghi "23 cổng".

---

## 6. Năm nguyên tắc xuyên suốt

1. **Hỏi công cụ, đừng đoán.** Tài liệu hướng dẫn của công cụ luôn thắng file skill — và ở nơi
   tài liệu hướng dẫn cũng sai, hệ thống **dò hỏi trực tiếp** thay vì đọc.
2. **Tính toán, đừng hỏi.** Bất cứ thứ gì ba mô hình sẽ trả lời ba kiểu thì phải suy ra bằng phép
   đếm.
3. **Biên dịch, đừng chép tay.** Kèm dấu đóng bằng mã băm, vì đã đo được rằng mô hình sẽ chép tay
   khi có thể.
4. **Mọi phép đo phải ra file**, và bước sau đọc file chứ không đọc trí nhớ hay hội thoại.
5. **In ra hậu quả, đừng chỉ đếm.** Độ bao phủ, văn bản đã bắt được, dòng tổng kết — mỗi thứ được
   thêm vào sau khi một khiếm khuyết có thật đã ẩn mình bên trong một con số trông rất ổn.

---

## 7. Hệ thống này đã được kiểm chứng thế nào

Không bằng lập luận, mà bằng ba phương pháp:

**Tiêm lỗi.** Sửa tài liệu đã giao để cố tình phá một thuộc tính, rồi kiểm tra xem cổng có bắt
được không. Một khẳng định rằng cổng bao phủ điều gì đó **không phải bằng chứng** rằng nó có.

**Chạy thật với nhiều mô hình AI khác nhau.** Cùng một fixture, cùng một câu lệnh, đổi mô hình.
Đây là cách phát hiện ra rằng khoảng trống nằm ở đâu:

| Mô hình | Kết quả trên cùng một template |
|---|---|
| Mô hình nhỏ | 1 vai trò trên 9 của bản chuẩn |
| Mô hình mạnh | 11 vai trò — nhưng một trong số đó phong *dòng tác giả đầu tiên* thành tiêu đề bài báo |
| Mô hình trung–cao | Đúng cả vai trò lẫn phần sửa style, và **tự khám phá ra** một cơ chế không ai chỉ |

**Nhìn bằng mắt.** Dựng ảnh trang của template và của tài liệu giao ra rồi so sánh. Đây là cách
tìm ra lỗi tiêu đề IN HOA — sau nhiều ngày mọi cổng đều xanh, chỉ vì chưa ai từng nhìn hai trang
cạnh nhau.

---

## 8. Giới hạn đã biết, nói thẳng

- **Không viết được công thức toán cho mọi trường hợp.** Công cụ ghi không xử lý được một số lệnh
  LaTeX; hệ thống nêu tên chúng và cổng kiểm tra sẽ từ chối tài liệu thay vì giao hàng hỏng.
- **Mọi nội dung rơi vào phân đoạn cuối cùng.** Công cụ ghi nối khối vào cuối phần thân, nên với
  template nhiều phân đoạn thì mọi phân đoạn trước đó rỗng. Đo được: template 2 phân đoạn để
  trống 1; template 30 phân đoạn để trống 29, mở ra là **28 trang trắng**. Đây là giới hạn kiến
  trúc, nay đã được một cổng đếm và nêu tên.
- **Bản đồ không sửa được style mà template đã định nghĩa, trừ khi được yêu cầu rõ.** Có cơ chế
  cho việc này, nhưng nó phải đi qua file chọn để quyết định đó được ghi lại.
- **Phần phán đoán vẫn là điểm yếu trên mọi mô hình đã thử.** Không hằng số nào, không cổng nào
  sửa được điều này. Thứ hệ thống làm được — và nay đã làm — là khiến **hậu quả hiện ra ngay tại
  thời điểm phán đoán được đưa ra**.

---

## 9. Quy mô

| Thành phần | Số dòng |
|---|---:|
| Skill phân tích — 6 script | ~2.280 |
| Skill dựng tài liệu — 2 script | ~2.330 |
| **Tổng mã** | **~4.600** |
| Tài liệu hướng dẫn kèm theo | ~1.300 dòng Markdown |

Phần lớn khối lượng không nằm ở thuật toán mà nằm ở **những chú thích ghi lại phép đo đã sinh ra
từng quyết định**. Đó là chủ ý: một quy tắc có phép đo kèm theo là quy tắc bác bỏ được, và người
đọc sau sẽ không "đơn giản hoá" nó đi. Chuyện ngược lại đã xảy ra thật trong chính dự án này —
một quy tắc kèm theo *niềm tin* thay vì *phép đo* đã sai suốt nhiều tháng mà không ai phát hiện.
