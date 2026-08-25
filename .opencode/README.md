# Cấu hình OpenCode cho DOCX Fidelity V3

OpenCode được giới hạn có chủ ý vào đúng cặp skill DOCX V3. Nguồn chính thức nằm ở
`.claude/skills/`; `.opencode/skills/` chỉ chứa symlink trỏ tới đúng các thư mục đó, nên chỉ có một
nơi để sửa và không cần bước copy nào sau khi cập nhật skill V3.

| Skill trong OpenCode | Nguồn chính thức |
|---|---|
| `analyzing-docx-template` | `.claude/skills/analyzing-docx-template/` |
| `building-docx-from-template` | `.claude/skills/building-docx-from-template/` |

`opencode.json` và `agent/docx.md` cố tình chỉ whitelist đúng hai tên này. Giữ luật deny wildcard
**trước** hai luật allow cụ thể: OpenCode coi các luật cụ thể đứng sau là luật ghi đè. Điều này ngăn
các skill `.claude` không liên quan, skill OpenCode toàn cục, và skill do OfficeCLI đóng gói lọt vào
tool `skill` của vận hành viên DOCX.

## Ngôn ngữ

Hai skill, file agent, và mọi artifact mà skill sinh ra đều viết bằng **tiếng Việt**. Các token đóng
băng vẫn giữ tiếng Anh — verdict, authority mode, khoá và enum YAML trong policy, tên file artifact,
lệnh OfficeCLI, tên phần tử OOXML — vì chúng có consumer bên ngoài: chính khối `permission` ở trên,
`opencode.json`, và toàn bộ log thực nghiệm đã ghi. Bảng thuật ngữ đầy đủ ở `docs/SKILLS_VI_GLOSSARY.md`;
kiểm tra bằng `tools/check_skill_translation.py`.

## Hợp đồng V3

Vận hành viên đi theo workflow Markdown và OfficeCLI của V3:

1. lập hồ sơ template thành bằng chứng Markdown và một hồ sơ template đã diễn tập;
2. đòi hỏi thẩm quyền từ policy cho công việc dạng hybrid hoặc managed-manuscript;
3. viết kế hoạch nội dung và kế hoạch dựng trước khi sửa đổi;
4. chỉ sửa đổi trên một bản copy bằng OfficeCLI, rồi đọc lại một cách độc lập;
5. ghi lại các delta thị giác/định dạng có phạm vi rõ và hoàn tất vòng lặp sửa chữa có giới hạn;
6. render và xem lại kết quả trước khi tuyên bố `QA VERIFIED`.

Script V2, việc dùng Pandoc để ghi DOCX, thao tác Python/OOXML, LibreOffice, và tự động hoá Word đều
không thuộc đường mặc định của OpenCode. V2 chỉ được dùng làm bằng chứng đối chiếu hình thức, gán
nhãn riêng, và nằm ngoài hai skill này.

## Kiểm chứng việc phát hiện skill và cấu hình

Chạy từ thư mục gốc của repo sau khi đổi cấu hình OpenCode hoặc đổi symlink:

```bash
readlink -f .opencode/skills/analyzing-docx-template
readlink -f .opencode/skills/building-docx-from-template
opencode debug agent docx
opencode run --agent docx "Do not mutate files. List the exact skills available through your skill tool."
```

Các đường dẫn phân giải ra phải là đúng hai thư mục `.claude/skills/...`, và agent đang chạy phải
liệt kê đúng `analyzing-docx-template` và `building-docx-from-template`.

## Môi trường kiểm chứng bằng mắt

Thao tác screenshot của OfficeCLI dùng Playwright Chromium. Chromium có thể đã được cài đúng mà
sandbox của agent vẫn chặn tiến trình trình duyệt con khởi động, và OfficeCLI báo việc đó là
`no_screenshot_backend`. Khi đó, một trình chạy rà soát thị giác trên máy chủ phải thực hiện đúng
lệnh screenshot ấy với quyền chạy trình duyệt. Đây là rào cản môi trường, không phải bằng chứng rằng
template hay đầu ra không được hỗ trợ. Hãy giữ lại đường dẫn contact sheet, lỗi chính xác, báo cáo
QA, và sổ ghi delta cho lần bàn giao đó.
