# Kế hoạch điều phối subagent

## Yêu cầu toàn cục

| ID | Nội dung rút gọn | Gói phải nhận |
|---|---|---|
|  |  |  |

## Gói công việc

| Gói | Mục tiêu duy nhất | Loại subagent | Yêu cầu áp dụng | Yêu cầu không áp dụng | Đầu vào/locator | Tệp đầu ra riêng | Phụ thuộc | Tiêu chí nghiệm thu | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |  | chưa giao |

## Quyền sở hữu tệp

| Tệp/thư mục | Chủ sở hữu duy nhất | Tác nhân khác được phép làm gì |
|---|---|---|
| `work/assignments/` | Agent chính | Subagent chỉ đọc hợp đồng của mình |
| `work/research/<theme>.md` | Subagent nghiên cứu được giao | Agent chính đọc và hợp nhất |
| `work/drafts/<section-id>.md` | Subagent viết phần được giao | Reviewer chỉ đọc và ghi nhận xét riêng |
| `work/reviews/<section-id>.md` | Reviewer được giao | Tác giả và agent chính đọc |
| `evidence.md` | Agent chính | Subagent không chỉnh trực tiếp |
| `requirement-matrix.md` | Agent chính | Subagent đề xuất thay đổi trong bàn giao |
| `manuscript.md` | Agent chính | Subagent không chỉnh trực tiếp |
| DOCX cuối | Agent chính | Reviewer/validator chỉ kiểm tra |

## Thứ tự tích hợp

1. 

## Kiểm tra điều phối

- Không có hai gói cùng sở hữu một tệp:
- Gói độc lập đã được gọi song song:
- Mọi gói có yêu cầu áp dụng và không áp dụng:
- Mọi yêu cầu cục bộ có đúng một gói chịu trách nhiệm chính:
- Reviewer không phải tác giả của phần được rà:
- Agent chính đã khử trùng nguồn và chuẩn hóa thuật ngữ trước khi hợp nhất:
