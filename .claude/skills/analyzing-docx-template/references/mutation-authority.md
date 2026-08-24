# Thẩm quyền sửa đổi

## Mục đích

Thẩm quyền sửa đổi là một hợp đồng tường minh, nói rõ cấu trúc nào của template được bảo vệ và cấu
trúc nào thuộc quyền của builder. Nó ngăn hai thất bại đối nghịch: từ chối một bản thảo đã có nội
dung dùng lại được chỉ vì nó mang hạ tầng Word đang sống, và xoá chính hạ tầng đó khi không có
thẩm quyền.

Thẩm quyền đến từ yêu cầu của người dùng, hoặc từ một `template-policy.md` đã được rà soát và đi kèm
template. Người khảo sát có thể soạn một policy đề xuất dựa trên bằng chứng, nhưng nó chưa phải thẩm
quyền để dựng cho tới khi người dùng chấp nhận. Thiếu một policy hoàn chỉnh thì mặc định chỉ có
`strict-slot`.

## Các mode thẩm quyền

| Mode | Builder được sửa | Ranh giới bắt buộc |
|---|---|---|
| `strict-slot` | Chỉ các slot ngữ nghĩa được nêu tên | Anchor đầu và cuối cho mọi slot |
| `hybrid-scaffold` | Các managed zone được nêu tên; mọi vùng khác vẫn được bảo toàn | Anchor và quyền sở hữu cho từng zone |
| `managed-manuscript` | Phần thân bản thảo đã khai báo, kể cả các cấu trúc tồn đọng thuộc quyền body | Anchor đầu/cuối của body, cộng một bản đồ tường minh các bề mặt được bảo toàn |

`managed-manuscript` không phải giấy phép trên toàn file. Section carrier và thuộc tính section,
hình học trang, header/footer, theme, và mọi hạng mục được liệt kê là bảo toàn, vẫn là hạ tầng, trừ
khi policy chuyển giao quyền sở hữu một cách tường minh.

## Các trường bắt buộc của policy

```yaml
mode: strict-slot | hybrid-scaffold | managed-manuscript
template_identity: optional SHA-256 or reviewed template version

preserve:
  - section_geometry
  - headers_and_footers
  - cover_page

managed:
  - main_body
  - tables
  - references

zones:
  - id: manuscript
    start: unique verified anchor
    end: unique verified anchor
    operation: replace | remove | append-before | append-after | fill-placeholder
    components: [heading, paragraph, list, table]

fields_and_bookmarks:
  toc: preserve | regenerate | remove
  heading_bookmarks: preserve | regenerate | remove
  other_bookmarks: preserve | regenerate | remove

media:
  content_owned: preserve | replace-from-input | remove
  template_owned: preserve

source_absences:
  cover: preserve | remove | generate
  conclusion: preserve | remove | generate
  figure_list: preserve | remove | regenerate

acceptance:
  required_checks: [validate, structural_readback, visual_qa]
```

Mọi cấu trúc không được bảo toàn đều phải có một quyết định về quyền sở hữu: `preserve`, `replace`,
`regenerate`, `remove`, hoặc `generate`. `generate` đòi hỏi một nguồn nội dung đã được duyệt và một
công thức đã thẩm định. Policy có thể liệt kê ngoại lệ theo từng thành phần, nhưng những câu mơ hồ
kiểu "dọn dẹp cái paper cũ đi" là không hợp lệ.

## Quy tắc thẩm định

1. Phân giải từng ranh giới managed zone trên một bản diễn tập và chứng minh nó là duy nhất.
2. Kiểm kê các field, bookmark, relationship, media và section carrier — cả loại được bảo vệ lẫn
   loại managed — trước mọi thao tác.
3. Diễn tập đúng thao tác thật của policy: xoá phần nội dung managed tồn đọng, chèn sentinel, và
   chạy mọi công thức tái sinh/xoá bỏ được yêu cầu.
4. Truy vấn lại bản copy. Bản kiểm kê phần bảo toàn phải khớp với bất biến được phép của nó; bản
   kiểm kê phần managed phải khớp với trạng thái sau mà policy dự kiến.
5. Render và xem điểm chuyển tiếp tại từng ranh giới managed zone và tại mọi bề mặt được tái sinh.

Dừng lại với `UNSUPPORTED` khi policy không hoàn chỉnh, khi một zone xung đột với một cấu trúc được
bảo toàn, hoặc khi một thao tác thuộc quyền sở hữu không có đường OfficeCLI/readback nào đã được
diễn tập. Tuyệt đối không biến một policy đề xuất thành giấy phép ngay trong lúc dựng.
