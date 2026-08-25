# Glossary — chuyển bộ skill DOCX sang tiếng Việt

Bảng thuật ngữ bắt buộc cho bản tiếng Việt của `analyzing-docx-template` và
`building-docx-from-template`. Chốt trước khi dịch; mọi file trong hai skill phải dùng đúng
các cặp dưới đây. Một thuật ngữ có hai cách gọi trong hai file khác nhau là lỗi dịch, vì các
quy tắc trong bộ skill này tham chiếu lẫn nhau bằng chính thuật ngữ.

Văn phong chuẩn lấy từ `skills/powerpoint/` — skill tiếng Việt đã có sẵn của dự án. Giữ giọng
kỹ thuật, trung tính, mệnh lệnh dứt khoát; không giọng chat, không emoji.

---

## 1. Token đóng băng — tuyệt đối không dịch

Đây không phải lựa chọn văn phong. Mỗi nhóm dưới đây có consumer bên ngoài file skill.

### 1.1. Định danh skill

`analyzing-docx-template`, `building-docx-from-template` — tên thư mục và trường `name:` trong
frontmatter. Được tham chiếu ở `.opencode/opencode.json`, khối `permission.skill` trong
`.opencode/agent/docx.md`, và `experiments/skill-eval/evals/evals.json`. Bắt buộc ASCII
kebab-case.

### 1.2. Tên artifact và quy ước thư mục

`request.md`, `template-profile.md`, `template-policy.md`, `content-plan.md`, `build-plan.md`,
`run-log.md`, `fidelity-delta.md`, `qa-report.md`, `rehearsal.docx` — cùng quy ước
`inputs/`, `work/`, `output/`.

Tên file cũng là tên relative link nội bộ giữa các file skill. Đổi tên là phải sửa mọi link.

### 1.3. Verdict token

`PROFILED`, `QUALIFIED`, `REPAIRABLE`, `UNSUPPORTED`, `REPAIRING`, `QA VERIFIED`,
`FORMALLY VERIFIED`, `REJECT`, `NOT RUN`, `BLOCKED — VISUAL BACKEND`, `PASS`, `FAIL`.

Đây là status code của pipeline. Toàn bộ log thực nghiệm dưới `experiments/docx-fidelity-v3/`
ghi bằng các token này; dịch chúng là cắt đứt khả năng đối chiếu với mọi run đã có.

Phần diễn giải quanh token thì dịch. Ví dụ đúng:

> Trả về `QUALIFIED` chỉ cho các slot đã diễn tập.

### 1.4. Authority mode

`strict-slot`, `hybrid-scaffold`, `managed-manuscript` — là giá trị của trường `mode:` trong
`template-policy.md`.

### 1.5. Khoá và enum YAML trong `template-policy.md`

Khoá: `mode`, `template_identity`, `preserve`, `managed`, `zones`, `id`, `start`, `end`,
`operation`, `components`, `fields_and_bookmarks`, `toc`, `heading_bookmarks`,
`other_bookmarks`, `media`, `content_owned`, `template_owned`, `source_absences`, `acceptance`,
`required_checks`.

Enum: `preserve`, `replace`, `regenerate`, `remove`, `generate`, `append-before`,
`append-after`, `fill-placeholder`, `validate`, `structural_readback`, `visual_qa`.

### 1.6. Giao diện kỹ thuật

Mọi lệnh và cờ OfficeCLI (`officecli validate`, `view … issues --json`, `screenshot`, `query`,
`get`, `set`, `add`, `remove`, `batch`, `save`, `close`, `help`), số hiệu `Gate 0`–`Gate 8`,
tên phần tử OOXML (`paraId`, `bookmark`, `sectPr`, `TOC`), và tên công cụ (`OfficeCLI`,
`Pandoc`, `LibreOffice`, `python-docx`, `Markdown`, `DOCX`, `MCP`, `CLI`).

---

## 2. Thuật ngữ giữ nguyên tiếng Anh trong câu tiếng Việt

Danh từ kỹ thuật của miền OOXML/OfficeCLI. Người dùng gặp đúng các từ này trong output của
công cụ, nên dịch chúng làm agent mất liên kết giữa chỉ dẫn và cái nó nhìn thấy. Đây cũng là
cách `skills/powerpoint/` đang làm với `shape`, `placeholder`, `layout`, `token`, `connector`.

| Thuật ngữ | Chú giải ở lần dùng đầu tiên | Số lần xuất hiện |
|---|---|---|
| `slot` | vùng nội dung có ranh giới rõ mà builder được phép điền | 65 |
| `anchor` | mốc định vị ổn định để tìm lại đúng vị trí trong tài liệu | 40 |
| `exemplar` | đoạn mẫu trong template dùng làm chuẩn đối chiếu định dạng | 33 |
| `readback` | đọc lại từ file đã lưu để xác nhận kết quả thật | 39 |
| `managed zone` | vùng policy giao quyền sửa cho builder | 16 |
| `section carrier` | đoạn mang thuộc tính section của Word | 9 |
| `template` | — (đã là từ mượn thông dụng) | — |
| `style`, `theme`, `numbering`, `bookmark`, `field`, `TOC`, `header`, `footer`, `media` | — (danh từ OOXML) | — |
| `contact sheet` | ảnh render thu nhỏ nhiều trang trên một tấm | 3 |
| `support matrix` | bảng liệt kê thành phần nào được hỗ trợ | 3 |
| `sentinel` | chuỗi đánh dấu tạm, phải xoá trước khi bàn giao | 4 |
| `orphan` | khối nội dung không thuộc nhóm nào | 2 |
| `gate` | chốt kiểm tra bắt buộc | 15 |
| `batch` | cụm thao tác chạy nguyên khối | 16 |
| `render`, `screenshot` | — | 32 / 12 |
| `delta` | phần chênh lệch so với exemplar | 21 |
| `scaffold` | khung tài liệu (gắn với mode `hybrid-scaffold`) | 13 |
| `policy` | bản giao quyền sửa đổi, tức `template-policy.md` | 74 |

`policy` có hai nghĩa và phải phân biệt:

- **Bản giao quyền sửa đổi** — tức `template-policy.md` và trường `mode:` của nó. Giữ tiếng Anh:
  "policy đã được duyệt", "thao tác thuộc quyền policy", "mode thẩm quyền".
- **Nghĩa chung chung**, như "default group policy" hay "default role policy" — không phải artifact
  nào cả. Dịch: "chính sách nhóm mặc định", "chính sách vai trò mặc định".

---

## 3. Thuật ngữ bắt buộc dịch

| Tiếng Anh | Tiếng Việt | Ghi chú |
|---|---|---|
| preserve / preserved / preservation | bảo toàn / được bảo toàn / vùng bảo toàn | Không dùng "giữ nguyên" — trùng nghĩa với "immutable" |
| immutable | bất khả xâm phạm | Dùng cho template gốc và nội dung gốc |
| rehearse / rehearsal | diễn tập / bản diễn tập | `rehearsal.docx` giữ nguyên tên file |
| repair / repair loop | sửa chữa / vòng lặp sửa chữa | |
| fidelity | độ trung thực | |
| coverage / coverage check | độ phủ / kiểm tra độ phủ | |
| content group | nhóm nội dung | |
| role | vai trò | |
| invariant | bất biến | |
| mutation / mutation authority | thao tác sửa đổi / thẩm quyền sửa đổi | |
| profile (danh từ) | hồ sơ | "hồ sơ template" |
| profile (động từ) | lập hồ sơ | |
| qualify / qualified / qualification | thẩm định / đã thẩm định / việc thẩm định | Token `QUALIFIED` vẫn giữ EN |
| ownership | quyền sở hữu | |
| boundary | ranh giới | |
| evidence | bằng chứng | |
| template identity | danh tính template | Trường YAML `template_identity` giữ EN |
| build (động từ) | dựng | "dựng tài liệu", theo `skills/powerpoint/` |
| deliver / delivery | bàn giao | theo `skills/powerpoint/` |
| verdict | phán quyết | |
| inspect / inspection | khảo sát | Dùng "kiểm tra" cho check/verify |
| recipe | công thức | |
| stale | tồn đọng | "nội dung tồn đọng" |
| flatten | làm phẳng | Nghĩa: hạ mọi thứ về định dạng body |
| placement | đặt nội dung | |
| normalize | chuẩn hoá | |
| front matter | phần đầu tài liệu | Không dịch thành "front matter" |
| readback (động từ) | đọc lại | "đọc lại xác nhận" khi câu cần nhấn mục đích. Danh từ vẫn giữ `readback` |
| claim | tuyên bố | Nghĩa ở đây là tuyên bố bàn giao. Khác `skills/powerpoint/`, nơi `claim` giữ tiếng Anh vì mang nghĩa phát biểu cần citation |

---

## 4. Cách viết câu mệnh lệnh

Bộ skill này sống bằng các cấm đoán tuyệt đối. Dịch nhẹ tay là mất lực điều khiển.

| Tiếng Anh | Tiếng Việt bắt buộc |
|---|---|
| Never … | Tuyệt đối không … |
| Do not … | Không được … |
| Must … | Bắt buộc … |
| Only … | Chỉ được … |
| Always … | Luôn luôn … |
| Prefer … | Ưu tiên … |
| … is required | … là bắt buộc |
| Stop and … | Dừng lại và … |

Giữ nguyên `**đậm**` ở đúng chỗ bản tiếng Anh nhấn mạnh.

---

## 5. Cách nói bị cấm

Theo `skills/powerpoint/RULE.md` mục 0, và áp dụng cho cả văn bản skill lẫn artifact agent sinh ra:

| Cấm | Dùng thay |
|---|---|
| "nguồn sự thật" (source of truth) | "tài liệu gốc dùng để đối chiếu", hoặc viết lại: "mọi quyết định lấy từ …" |
| "đã verify" | "đã kiểm tra đối chiếu" |
| "pass gate" | "qua gate" |
| "hard cap" | "giới hạn cứng" |
| "AI-gen" | "nội dung do mô hình tạo" |

Không dùng emoji, lời dẫn kiểu chat, câu cảm thán trong file skill.

---

## 6. Quy tắc dịch cơ học

Chỉ văn xuôi thay đổi. Copy nguyên xi, không đụng tới:

- Relative link và tên file: `[RULE.md](RULE.md)`, `[qa-gates.md](references/qa-gates.md)`
- Nội dung trong code fence và inline code
- Khoá YAML và giá trị enum
- Lệnh CLI, tên cờ
- Trường `name:` trong frontmatter
- Số hiệu gate, số thứ tự quy tắc

Trường `description:` trong frontmatter viết **song ngữ**: câu tiếng Việt, giữ nguyên các từ
khoá tiếng Anh `DOCX`, `template`, `Markdown`, `OfficeCLI`, `slot`, `docx`, để skill vẫn được
kích hoạt bởi prompt tiếng Anh.

---

## 7. Ngôn ngữ của artifact

Bản tiếng Việt bổ sung một quy tắc chưa từng có trong bản tiếng Anh: mọi artifact do skill sinh
ra (`request.md`, `template-profile.md`, `template-policy.md`, `content-plan.md`,
`build-plan.md`, `run-log.md`, `fidelity-delta.md`, `qa-report.md`) phải viết bằng tiếng Việt,
trừ các token đóng băng ở mục 1.

Trước đây không file nào trong skill quy định điều này; artifact ra tiếng Anh chỉ vì `CLAUDE.md`
ép, mà `CLAUDE.md` thì không áp dụng cho agent OpenCode. Quy tắc phải nằm trong `RULE.md` của
cả hai skill.

**Phần trích nguyên văn thắng quy tắc ngôn ngữ.** Yêu cầu gốc của người dùng, text đọc ra từ tài
liệu, lệnh đã chạy, thông báo lỗi, và mọi bản ghi trước/sau đều chép đúng ngôn ngữ gốc của chúng.
`request.md` yêu cầu chép nguyên văn yêu cầu của người dùng; nếu yêu cầu đó bằng tiếng Anh thì nó ở
lại tiếng Anh. Dịch một thứ đáng lẽ phải nguyên văn là phá chính bằng chứng đó.
