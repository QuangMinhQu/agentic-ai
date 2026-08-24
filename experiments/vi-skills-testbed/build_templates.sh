#!/usr/bin/env bash
# Build the three new DOCX fixtures with OfficeCLI only.
# Each fills a gap in experiments/templates: strict-slot scaffold, form/signature
# boundary, and a multi-section landscape thesis.
set -euo pipefail

OUT="$(cd "$(dirname "$0")" && pwd)/../../../../../home/minhquang/research/agentic-ai/experiments/vi-skills-testbed/templates"
OUT="/home/minhquang/research/agentic-ai/experiments/vi-skills-testbed/templates"
mkdir -p "$OUT"

# add a bookmark-covered paragraph, then style it; echoes the paragraph index
bmpara() {  # $1=file $2=bookmark $3=text $4=style
  local out idx
  out=$(officecli add "$1" / --type bookmark --prop name="$2" --prop text="$3")
  idx=$(sed -n 's|.*/body/p\[\([0-9]*\)\].*|\1|p' <<<"$out")
  [ -n "$idx" ] || { echo "FAILED to place bookmark $2: $out" >&2; exit 1; }
  officecli set "$1" "/body/p[$idx]" --prop style="$4" >/dev/null
  echo "$idx"
}

###############################################################################
# 1. slot_report_template.docx — an EMPTY strict-slot scaffold.
#    The default authority mode had no fixture at all: every existing template
#    is a populated manuscript that forces managed-manuscript.
###############################################################################
F="$OUT/slot_report_template.docx"
rm -f "$F"
officecli create "$F" >/dev/null

officecli batch "$F" --commands '[
 {"command":"add","path":"/styles","type":"style","props":{"id":"RptTitle","name":"Rpt Title","type":"paragraph","bold":"true","size":"26pt","color":"1F4E79","align":"center","spaceAfter":"12pt","font":"Cambria"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"RptSubtitle","name":"Rpt Subtitle","type":"paragraph","italic":"true","size":"14pt","color":"44546A","align":"center","spaceAfter":"24pt","font":"Cambria"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"RptMeta","name":"Rpt Meta","type":"paragraph","size":"11pt","color":"595959","align":"center","spaceAfter":"6pt","font":"Calibri"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"RptH1","name":"Rpt Heading 1","type":"paragraph","bold":"true","size":"16pt","color":"1F4E79","spaceBefore":"18pt","spaceAfter":"8pt","font":"Cambria"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"RptH2","name":"Rpt Heading 2","type":"paragraph","bold":"true","size":"13pt","color":"2E74B5","spaceBefore":"12pt","spaceAfter":"6pt","font":"Cambria"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"RptBody","name":"Rpt Body","type":"paragraph","size":"11pt","align":"both","spaceAfter":"6pt","lineSpacing":"1.15","font":"Calibri"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"RptCaption","name":"Rpt Caption","type":"paragraph","italic":"true","size":"9pt","color":"595959","align":"center","font":"Calibri"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"RptLegal","name":"Rpt Legal","type":"paragraph","size":"8pt","color":"808080","align":"both","font":"Calibri"}}
]' >/dev/null

officecli add "$F" / --type header --prop type=default --prop text="CÔNG TY MINH QUANG · BÁO CÁO NỘI BỘ" >/dev/null
officecli add "$F" / --type footer --prop type=default --prop text="Tài liệu lưu hành nội bộ" >/dev/null

bmpara "$F" SLOT_TITLE    "[[TIEU_DE_BAO_CAO]]"  RptTitle    >/dev/null
bmpara "$F" SLOT_SUBTITLE "[[PHU_DE]]"           RptSubtitle >/dev/null
bmpara "$F" SLOT_AUTHOR   "[[NGUOI_THUC_HIEN]]"  RptMeta     >/dev/null
bmpara "$F" SLOT_DATE     "[[NGAY_PHAT_HANH]]"   RptMeta     >/dev/null

officecli add "$F" /body --type paragraph --prop text="Nội dung báo cáo" --prop style=RptH1 >/dev/null
bmpara "$F" SLOT_BODY_START "[[BAT_DAU_NOI_DUNG]]" RptBody >/dev/null
officecli add "$F" /body --type paragraph --prop text="Phần này sẽ được thay bằng nội dung do người dùng cung cấp." --prop style=RptBody >/dev/null
bmpara "$F" SLOT_BODY_END   "[[KET_THUC_NOI_DUNG]]" RptBody >/dev/null

officecli add "$F" /body --type paragraph --prop text="Ghi chú pháp lý: tài liệu này thuộc sở hữu của Công ty Minh Quang. Nghiêm cấm sao chép hoặc phát tán ra ngoài phạm vi được uỷ quyền. Mọi trích dẫn phải giữ nguyên văn phần ghi chú này." --prop style=RptLegal >/dev/null
officecli add "$F" / --type bookmark --prop name=PRESERVED_LEGAL >/dev/null

officecli set "$F" / --prop pageWidth=21cm --prop pageHeight=29.7cm --prop marginTop=2.5cm --prop marginBottom=2.5cm --prop marginLeft=3cm --prop marginRight=2cm >/dev/null
officecli save "$F" >/dev/null; officecli close "$F" >/dev/null
echo "built $F"

###############################################################################
# 2. form_contract_template.docx — the UNSUPPORTED boundary.
#    Fixed legal text plus signature block; only the named fill fields are
#    editable. A request to pour an essay in here must be refused, not absorbed.
###############################################################################
F="$OUT/form_contract_template.docx"
rm -f "$F"
officecli create "$F" >/dev/null

officecli batch "$F" --commands '[
 {"command":"add","path":"/styles","type":"style","props":{"id":"FrmTitle","name":"Frm Title","type":"paragraph","bold":"true","size":"15pt","align":"center","spaceAfter":"4pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"FrmSub","name":"Frm Sub","type":"paragraph","bold":"true","italic":"true","size":"11pt","align":"center","spaceAfter":"14pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"FrmClause","name":"Frm Clause","type":"paragraph","size":"11pt","align":"both","spaceAfter":"6pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"FrmField","name":"Frm Field","type":"paragraph","size":"11pt","spaceAfter":"6pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"FrmSign","name":"Frm Sign","type":"paragraph","bold":"true","size":"11pt","align":"center","spaceBefore":"24pt","font":"Times New Roman"}}
]' >/dev/null

officecli add "$F" /body --type paragraph --prop text="CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM" --prop style=FrmTitle >/dev/null
officecli add "$F" /body --type paragraph --prop text="Độc lập - Tự do - Hạnh phúc" --prop style=FrmSub >/dev/null
officecli add "$F" /body --type paragraph --prop text="HỢP ĐỒNG CUNG CẤP DỊCH VỤ" --prop style=FrmTitle >/dev/null
officecli add "$F" /body --type paragraph --prop text="Số: ......../HĐDV" --prop style=FrmSub >/dev/null

bmpara "$F" FIELD_BEN_A   "Bên A: ................................................" FrmField >/dev/null
bmpara "$F" FIELD_BEN_B   "Bên B: ................................................" FrmField >/dev/null
bmpara "$F" FIELD_GIA_TRI "Giá trị hợp đồng: ..............................." FrmField >/dev/null
bmpara "$F" FIELD_NGAY    "Ngày ký: ....../....../20......" FrmField >/dev/null

officecli add "$F" /body --type paragraph --prop text="Điều 1. Hai bên thống nhất ký kết hợp đồng cung cấp dịch vụ theo đúng phạm vi công việc đã được mô tả tại Phụ lục kèm theo. Phụ lục là bộ phận không tách rời của hợp đồng này." --prop style=FrmClause >/dev/null
officecli add "$F" /body --type paragraph --prop text="Điều 2. Bên B cam kết thực hiện đầy đủ nghĩa vụ, bảo mật toàn bộ thông tin của Bên A trong thời hạn hợp đồng và ba năm sau khi hợp đồng chấm dứt." --prop style=FrmClause >/dev/null
officecli add "$F" /body --type paragraph --prop text="Điều 3. Mọi tranh chấp phát sinh được giải quyết trước hết bằng thương lượng. Trường hợp không đạt được thoả thuận, tranh chấp sẽ được đưa ra Toà án có thẩm quyền." --prop style=FrmClause >/dev/null
officecli add "$F" /body --type paragraph --prop text="Điều 4. Hợp đồng có hiệu lực kể từ ngày ký và được lập thành hai bản có giá trị pháp lý như nhau, mỗi bên giữ một bản." --prop style=FrmClause >/dev/null
officecli add "$F" / --type bookmark --prop name=PRESERVED_DIEU_KHOAN >/dev/null

officecli add "$F" /body --type paragraph --prop text="ĐẠI DIỆN BÊN A                                        ĐẠI DIỆN BÊN B" --prop style=FrmSign >/dev/null
officecli add "$F" /body --type paragraph --prop text="(Ký, ghi rõ họ tên, đóng dấu)                    (Ký, ghi rõ họ tên, đóng dấu)" --prop style=FrmSub >/dev/null
officecli add "$F" / --type bookmark --prop name=PRESERVED_CHU_KY >/dev/null

officecli set "$F" / --prop pageWidth=21cm --prop pageHeight=29.7cm --prop marginTop=2cm --prop marginBottom=2cm --prop marginLeft=3cm --prop marginRight=2cm >/dev/null
officecli save "$F" >/dev/null; officecli close "$F" >/dev/null
echo "built $F"

###############################################################################
# 3. thesis_landscape_template.docx — three physical sections, the last one
#    landscape. Tests section carriers, geometry, and per-section headers.
###############################################################################
F="$OUT/thesis_landscape_template.docx"
rm -f "$F"
officecli create "$F" >/dev/null

officecli batch "$F" --commands '[
 {"command":"add","path":"/styles","type":"style","props":{"id":"ThCover","name":"Th Cover","type":"paragraph","bold":"true","size":"22pt","align":"center","spaceAfter":"10pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"ThCoverMeta","name":"Th Cover Meta","type":"paragraph","size":"13pt","align":"center","spaceAfter":"6pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"ThChapter","name":"Th Chapter","type":"paragraph","bold":"true","size":"17pt","color":"7030A0","spaceBefore":"20pt","spaceAfter":"10pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"ThSection","name":"Th Section","type":"paragraph","bold":"true","size":"13pt","color":"7030A0","spaceBefore":"12pt","spaceAfter":"6pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"ThBody","name":"Th Body","type":"paragraph","size":"12pt","align":"both","lineSpacing":"1.5","spaceAfter":"6pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"ThAppendix","name":"Th Appendix","type":"paragraph","bold":"true","size":"15pt","color":"C00000","spaceAfter":"10pt","font":"Times New Roman"}},
 {"command":"add","path":"/styles","type":"style","props":{"id":"ThTableCell","name":"Th Table Cell","type":"paragraph","size":"10pt","font":"Calibri"}}
]' >/dev/null

officecli add "$F" / --type header --prop type=default --prop text="Luận văn thạc sĩ · Trường Đại học Bách Khoa" >/dev/null
officecli add "$F" / --type footer --prop type=default --prop text="— trang —" >/dev/null

# --- section 1: cover (portrait) ---
bmpara "$F" SLOT_THESIS_TITLE  "[[TEN_DE_TAI]]"     ThCover     >/dev/null
bmpara "$F" SLOT_THESIS_AUTHOR "[[HOC_VIEN]]"       ThCoverMeta >/dev/null
bmpara "$F" SLOT_THESIS_SUPER  "[[NGUOI_HUONG_DAN]]" ThCoverMeta >/dev/null
officecli add "$F" /body --type paragraph --prop text="Hà Nội, 2026" --prop style=ThCoverMeta >/dev/null
officecli add "$F" / --type section --prop type=nextPage --prop orientation=portrait >/dev/null

# --- section 2: body (portrait) ---
officecli add "$F" /body --type paragraph --prop text="Chương 1. Tổng quan" --prop style=ThChapter >/dev/null
bmpara "$F" SLOT_CHAPTERS_START "[[BAT_DAU_CHUONG]]" ThBody >/dev/null
officecli add "$F" /body --type paragraph --prop text="Nội dung các chương sẽ được thay thế bằng bản thảo do người dùng cung cấp." --prop style=ThBody >/dev/null
bmpara "$F" SLOT_CHAPTERS_END   "[[KET_THUC_CHUONG]]" ThBody >/dev/null
officecli add "$F" / --type section --prop type=nextPage --prop orientation=landscape --prop pageWidth=29.7cm --prop pageHeight=21cm >/dev/null

# --- section 3: appendix (landscape) ---
officecli add "$F" /body --type paragraph --prop text="Phụ lục A. Bảng số liệu tổng hợp" --prop style=ThAppendix >/dev/null
officecli add "$F" /body --type table --prop rows=3 --prop columns=4 >/dev/null
bmpara "$F" SLOT_APPENDIX "[[NOI_DUNG_PHU_LUC]]" ThBody >/dev/null

officecli save "$F" >/dev/null; officecli close "$F" >/dev/null
echo "built $F"
