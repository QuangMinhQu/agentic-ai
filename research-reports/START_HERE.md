# Bắt đầu ở đây

Project này đã được cấu hình sẵn cho ARIS. Mở terminal trong thư mục này, gõ `claude`,
rồi dùng các lệnh dưới đây.

## Cấu hình của máy này

| | |
|---|---|
| Executor | Claude Code (Opus) |
| Reviewer | **Gemini** qua MCP `gemini-review` (API free tier) — khác model family nên vẫn là cross-model review thật |
| Reviewer dự phòng | `— reviewer: manual` → mở trang local, bạn dán prompt sang ChatGPT/Gemini web rồi dán kết quả về |
| GPU | **Không có.** Mọi experiment phải chạy được trên CPU |
| Mặc định | `effort: balanced`, `assurance: draft`, `AUTO_PROCEED: true`, artifact viết bằng tiếng Anh |

Chi tiết ràng buộc nằm trong `CLAUDE.md` — Claude đọc file đó mỗi session, không cần bạn nhắc lại.

## Mạch chính

```
/idea-discovery "hướng nghiên cứu cụ thể"      # W1  → IDEA_REPORT.md, EXPERIMENT_PLAN.md
/experiment-bridge                              # W1.5 → code chạy được + EXPERIMENT_LOG.md
/auto-review-loop "phạm vi"                     # W2  → vòng lặp review → sửa → review lại
/paper-writing "NARRATIVE_REPORT.md"            # W3  → paper/main.pdf
```

Hoặc chạy một phát cả chuỗi:

```
/research-pipeline "hướng nghiên cứu" — effort: balanced
```

Sau khi có phản biện / muốn nộp lại:

```
/rebuttal "paper/ + reviews" — venue: ICML      # W4
/resubmit-pipeline "paper/" — venue: NeurIPS    # W5
/paper-talk "paper/" — venue: ICLR              # W6
```

> ⚠️ `/idea-discovery "NLP"` cho ra rác. Càng cụ thể càng tốt:
> `/idea-discovery "factorization gap trong discrete diffusion language models"`.

## Tham số hay dùng

```
— effort: lite | balanced | max | beast        # tốn bao nhiêu token / bao nhiêu vòng
— assurance: draft | conference-ready | submission
— difficulty: medium | hard                    # độ gắt của reviewer (KHÔNG dùng nightmare, cần codex exec)
— venue: ICLR | NeurIPS | ICML | ACL | ...
— reviewer: manual                             # đổi sang review thủ công
— human checkpoint: true                       # dừng lại hỏi ý bạn ở mỗi gate
```

Ví dụ: `/auto-review-loop "method section" — effort: max — difficulty: hard`

## Skill lẻ hay dùng

| Việc | Lệnh |
|---|---|
| Đọc nhanh 1 paper arXiv | `/alphaxiv <url>` |
| Tìm + tổng hợp literature | `/research-lit "chủ đề"` |
| Kiểm tra idea đã ai làm chưa | `/novelty-check "mô tả idea"` |
| Mài một hướng còn mơ hồ | `/research-refine "hướng thô"` |
| Kiểm tra code eval có gian lận không | `/experiment-audit` |
| Viết memo từ chối mạnh nhất cho paper của mình | `/kill-argument` |
| Kiểm tra mọi `\cite{}` có thật không | `/citation-audit` |
| Xuất báo cáo MD/JSON ra HTML đẹp để đọc | `/render-html <file.md>` |
| Xem knowledge base đã tích luỹ | `research-wiki/index.md` |

## Vì máy không có GPU

- Thiết kế experiment theo hướng: model nhỏ, dataset con, ít seed, run ngắn; hoặc dùng
  checkpoint đã public để inference; hoặc phân tích lại số liệu đã công bố.
- Nếu một plan bắt buộc phải có GPU, Claude được yêu cầu **nói thẳng** và đề xuất bản thu nhỏ,
  chứ không được im lặng viết plan giả định có GPU.
- Đừng dùng `— difficulty: nightmare` (cần `codex exec`, không có trên máy này).

## Khi hỏng

| Triệu chứng | Xử lý |
|---|---|
| Review call báo lỗi key | `aris-reviewer-key` |
| Gemini trả 429 (hết quota free) | Chờ vài phút, hoặc chạy lại với `— reviewer: manual` |
| Không thấy slash command | `aris-doctor`, rồi restart Claude Code |
| Cần compile LaTeX | `aris-latex` (cài texlive, cần sudo password) |
| Muốn thêm skill đã loại | `bash ~/auto-claude-code-research-in-sleep/tools/install_aris.sh --skills <tên>` |
| Cập nhật ARIS | `cd ~/auto-claude-code-research-in-sleep && git pull` rồi chạy lại `aris-init .` |

## Chạy qua đêm

`AUTO_PROCEED: true` là mặc định nên pipeline tự đi tiếp ở mọi gate. Đúng nghĩa
"research in sleep": bật `/research-pipeline` hoặc `/auto-review-loop` rồi đi ngủ.
Sáng ra đọc `AUTO_REVIEW.md` + `.aris/traces/` để xem reviewer đã nói gì.
