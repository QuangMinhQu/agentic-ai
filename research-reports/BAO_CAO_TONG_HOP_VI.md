# Báo cáo tổng hợp nghiên cứu: Agentic AI & Agent Skills

**Ngày:** 2026-07-28 · **Mục đích:** Bản trình bày tiếng Việt đầy đủ các phát hiện của dự án, dùng để báo cáo với giảng viên hướng dẫn.

**Nguồn:** tổng hợp từ 6 tài liệu nghiên cứu đã thực hiện trong dự án —
`research.md` (cập nhật SOTA), `building-effective-agents-academic-lineage.md`
(truy gốc học thuật, 1029 dòng), `skills-design-survey.md` (khảo sát doctrine
thiết kế skill), `skills-evidence-report.md` (bằng chứng thực nghiệm về skill),
`KNOWLEDGE_SYNTHESIS.md` (tổng hợp chéo 3 tài liệu đầu), và `research-wiki/`
(12 paper đã được enrich, 6 claim, 16 quan hệ).

**Mức độ tin cậy bằng chứng — xếp từ yếu đến mạnh:**

1. Bài blog "Building Effective Agents" của Anthropic — blog kỹ thuật, **0 số
   liệu thực nghiệm được báo cáo**, URL có thể thay đổi nội dung.
2. Doctrine viết skill (Anthropic, OpenAI, cộng đồng Superpowers) — tài liệu
   vendor + phương pháp luận cộng đồng, không có nghiên cứu có kiểm soát nào
   đứng sau các quy tắc về "văn phong".
3. Tài liệu thực nghiệm về Agent Skills — 11/12 paper là preprint arXiv
   2025–2026, 0–2 trích dẫn, mọi số liệu đọc từ abstract/tóm tắt AI chứ không
   phải PDF gốc.
4. Tài liệu học thuật về pattern mà D1 phát hiện — CHI 2022, ICLR/NeurIPS/
   ICML/TMLR, cộng với gốc rễ tiền-LLM từ 1978.

---

# PHẦN A — MỌI THỨ LIÊN QUAN ĐẾN AGENTIC

## A0. Kết luận một-đoạn

Xuyên suốt cả pattern agentic (workflow/agent) lẫn skill, ba phát hiện lặp đi
lặp lại dưới các tên gọi khác nhau:

**Một: "có bộ kiểm chứng bên ngoài hay không" là biến số quyết định mọi thứ.**
Mọi pattern hoạt động tốt — coding agent, vòng lặp evaluator-optimizer ở chế
độ R3, thư viện skill có gate kiểm chứng, harness execute-verify-fix — đều
hoạt động vì tín hiệu phản hồi đến từ **bên ngoài** bộ sinh (generator); mọi
pattern thất bại đều xảy ra ở nơi tín hiệu đó vắng mặt.

**Hai: ngành công nghiệp bán ra "phát biểu vấn đề" trong khi tổ tiên học thuật
từng có "cơ chế" thật.** Contract Net (1980) có đấu thầu; Mixture-of-Experts
có huấn luyện đồng thời (joint training); Shingo có sự bất khả thi vật lý;
Voyager có tự-kiểm-chứng — phiên bản thời LLM của mỗi ý tưởng trên đã thay cơ
chế đó bằng... một câu prompt.

**Ba: uy tín (authority) thắng bằng chứng (evidence) trong lĩnh vực này.** Một
bài blog không có số liệu đo lường nào trở thành taxonomy thống trị cả ngành
chỉ 7 tháng sau khi một catalogue peer-reviewed với phân tích trade-off đầy đủ
đã tồn tại. Doctrine về "văn phong" skill được dạy phổ biến, và khi đo được,
hiệu ứng chỉ ở mức ±1 điểm phần trăm với khoảng tin cậy chạm 0.

---

## A1. Nguồn gốc học thuật của "Building Effective Agents" (Anthropic, 12/2024)

Đây là bài blog kỹ thuật của Erik Schluntz và Barry Zhang, **không phải một
bài báo khoa học**: không có peer review, không có phần phương pháp, không có
kết quả đánh giá công bố. Toàn bộ cơ sở thực nghiệm chỉ là một câu: các tác
giả "đã làm việc với hàng chục đội xây dựng LLM agent". **Không có một con số
định lượng nào trong toàn bài.** Vậy mà nó đã trở thành **taxonomy được dùng
nhiều nhất trong lĩnh vực agent pattern**, kể cả trong các công trình
peer-reviewed. Đây tự nó là một phát hiện nghiên cứu: một blog post với 0 số
liệu đang đóng vai trò tài liệu tham chiếu định hình cả ngành.

Bài viết còn là **tài liệu "sống"** — URL đã đổi 3 lần
(`/research/` → `/news/` → `/engineering/`), danh sách framework được nêu
trong bài đã thay đổi (LangGraph/Bedrock/Rivet/Vellum → Claude Agent SDK/AWS
Strands/Rivet/Vellum) mà không có version identifier nào để phân biệt.

### 10 trường phái học thuật mà bài blog âm thầm vay mượn

Bài blog đọc như một giọng văn thống nhất, nhưng thực ra là sự hội tụ của
**10 truyền thống nghiên cứu khác nhau**, mỗi truyền thống có hàng thập kỷ kết
quả tiêu cực (negative results) mà bài blog không kế thừa:

| # | Trường phái | Venue chính | Đóng góp cho bài blog | Điều bài blog bỏ sót |
|---|---|---|---|---|
| S1 | Hệ đa-agent phân tán | AAMAS, JAAMAS | Orchestrator-workers, định nghĩa agent | Chi phí phối hợp tăng siêu tuyến tính; phân bổ nhiệm vụ là bài toán khó có giao thức riêng |
| S2 | Planning cổ điển & điều khiển robot phân lớp | AIJ, IJCAI, ICAPS | Chính trục workflow↔agent | Cuộc tranh luận deliberative-vs-reactive cuối thập niên 1980 đã được giải quyết bằng **kiến trúc ba lớp lai (hybrid)**, không phải chọn một phe |
| S3 | Kiến trúc nhận thức (cognitive architecture) | Cognitive Science, TMLR | Khái niệm "augmented LLM" | Bộ nhớ phải được **phân loại** (working/episodic/semantic/procedural); coi "memory" là một hộp duy nhất là thiếu đặc tả |
| S4 | Hierarchical RL | NeurIPS, ICML, AIJ | Orchestrator-workers, điều kiện dừng | Trừu tượng hoá thời gian có ngữ nghĩa hình thức (options/SMDP); điều kiện kết thúc là đối tượng thiết kế bậc nhất |
| S5 | Kiến trúc phần mềm & workflow pattern | ICSE, FSE, JSS, TOSEM | Cả 5 pattern workflow | Các pattern này đã được lập catalogue và phân tích hình thức **hơn 20 năm trước** kèm tài liệu trade-off mà bài blog thiếu |
| S6 | HCI & tương tác người-máy tự động hoá | CHI, UIST, IEEE T-SMC | Human checkpoint, transparency | "Mức độ tự động hoá" là đối tượng nghiên cứu 45 năm tuổi; "hiện các bước lập kế hoạch" ≠ minh bạch |
| S7 | NLP prompting & inference-time scaling | ACL, NeurIPS, ICLR | Chaining, voting, evaluator-optimizer | Hầu hết các kỹ thuật này có trần hiệu năng đã biết và kết quả tiêu cực đã công bố |
| S8 | Kỹ thuật chất lượng/độ tin cậy | (công nghiệp) | Poka-yoke, guardrail, phòng thủ theo lớp | Mistake-proofing là học thuyết **kiểm tra tại nguồn** (source inspection): chặn ngay lúc tạo lỗi, không phải phát hiện ở hạ nguồn |
| S9 | Khoa học đo lường cho agent | NeurIPS D&B, TMLR | SWE-bench, "đo rồi lặp" | Leaderboard chỉ tính accuracy gây hiểu lầm hệ thống; phải báo cáo cả chi phí lẫn độ tin cậy |
| S10 | Mô hình hình thức của tính toán & tương tranh | LICS, CONCUR, Petri Nets | Ngữ nghĩa thực thi ngầm ẩn của cả 5 pattern | Luồng điều khiển có vòng lặp, checkpoint, khôi phục có ngữ nghĩa hình thức (Statecharts, Petri net) với các thuộc tính có thể quyết định (reachability, deadlock, liveness) mà mô tả prose không thể diễn đạt |

**S10 là thiếu sót lớn nhất.** 5 pattern của Anthropic được mô tả bằng văn xuôi
và sơ đồ hộp; nhưng các hệ thống thực sự triển khai chúng — LangGraph,
Temporal, Restate, mọi agent runtime durable-execution — đều là **máy trạng
thái (state machine)**, và độ tin cậy của chúng đến từ thực tế đó chứ không
phải từ mô tả pattern. Những thuộc tính người dùng thực sự cần từ một agent
harness — nó có dừng không, có deadlock không, một run bị gián đoạn có resume
được không, một retry có idempotent không — đều là câu hỏi **có thể quyết
định được** trong S10 và **không thể trả lời được** trong từ vựng của bài
blog.

---

## A2. Phát hiện thống nhất mạnh nhất: "sự tồn tại của bộ kiểm chứng" quyết định tất cả

Đây là kết quả xuyên-tài-liệu mạnh nhất, không tài liệu nào tự nói ra một
mình — chỉ hiện ra khi ghép cả ba lại:

| Lĩnh vực | Trường hợp có kiểm chứng ngoài (hoạt động) | Trường hợp không có (thất bại / chưa chứng minh) |
|---|---|---|
| Vòng lặp evaluator-optimizer | Chế độ R3 — bộ test, compiler, tool, model khác họ: CRITIC (ICLR 2024), Lightman et al. (ICLR 2024) | R1 tự-sửa nội tại: **thất bại**, làm suy giảm reasoning (Huang et al., ICLR 2024). R2 evaluator cùng họ model — đúng chế độ sơ đồ Anthropic vẽ — chưa đủ bằng chứng, kế thừa self-enhancement bias |
| Sự phù hợp theo domain | Coding: compiler + test là bộ kiểm chứng ngoài miễn phí, nhanh (SWE-agent, NeurIPS 2024) | Dịch văn học — chính ví dụ của Anthropic — là trường hợp yếu nhất, tiêu chí là "gu thẩm mỹ" |
| Thư viện skill | Voyager: skill chỉ được nhận vào sau khi tự-kiểm-chứng; bỏ bước này mất **73%** hiệu năng (TMLR 2024, mỏ neo peer-reviewed duy nhất). SkillWeaver: API được test đơn vị, WebArena 25%→38% | SkillsBench: skill tự sinh đạt **−8,1 đến −11,5 điểm %** trong khi skill được tuyển chọn đạt +18,2 đến +24,8 điểm % |
| Thiết kế harness | Cùng một lựa chọn skill cho ra **+13,4 điểm %** dưới harness hoàn tất được vòng execute-verify-fix | Chỉ **+5,8 điểm %** dưới harness dừng lại sau bước "suy luận" |
| Thực thi dài hạn (long-horizon) | — | Độ chính xác từng bước **suy giảm** theo độ dài lịch sử, và model tự-điều-kiện-hoá (self-condition) trên chính lỗi trước đó của nó (Sinha et al., ICLR 2026) |

**Quy tắc tổng hợp:** giá trị của một năng lực agent tỉ lệ với việc bao nhiêu
phần tín hiệu phản hồi của nó đến từ **bên ngoài** bộ sinh, và vòng lặp đó
phải thực sự được **harness thực thi**, không chỉ được **mô tả** trong
instruction. Viết "hãy validate, rồi sửa, rồi lặp lại" vào một SKILL.md không
phải là cơ chế — đó chỉ là một lời đề nghị.

---

## A3. Thất bại cấu trúc lặp lại: cơ chế bị thay bằng prompt

| Ý tưởng | Cơ chế của tổ tiên | Cách LLM hiện đại triển khai | Cái đã mất |
|---|---|---|---|
| Orchestrator-workers | Contract Net (1980): thông báo → đấu thầu → trao thầu; đấu thầu **tự bộc lộ** năng lực của worker | Một LLM trung tâm phân công đơn phương từ một prompt | Không có cơ chế khám phá năng lực, không có cách sửa một dự đoán sai |
| Routing | Mixture-of-Experts (Jacobs 1991): gate và expert huấn luyện **đồng thời**; expert chuyên môn hoá **vì** gate route đến nó | Một prompt phân loại zero-shot không hiệu chỉnh, đặt trước các prompt downstream soạn riêng biệt | Vòng đồng thích ứng gate/expert; tỉ lệ route sai là nguồn lỗi chính và gần như không bao giờ được đo |
| Poka-yoke tool | Shingo (1986): kiểm tra tại nguồn — làm cho lỗi **bất khả thi về mặt vật lý** | Validate schema sau lệnh gọi, trả lỗi về cho model | Có sẵn kiểm tra tại nguồn thật sự (constrained decoding) nhưng không được dùng; cái đang triển khai là phát hiện hạ nguồn mang tên poka-yoke |
| Workflow ↔ agent | Kiến trúc ba lớp (Gat 1998): quyền override tường minh giữa các lớp | Một cái "núm vặn" giữa workflow và agent | Sự kết hợp phân lớp mà robot học đã giải quyết 30 năm trước; người thực hành phải tự phát minh lại một cách tuỳ tiện |
| Thư viện skill | Voyager (TMLR 2024): việc nhận skill có gate tự-kiểm-chứng | "Agent sẽ tự viết skill của mình" như một hướng phát triển tương lai (Anthropic) | Chính cơ chế gate kiểm chứng — lý do vì sao skill tự sinh hiện đo được là **âm** |

**Dạng tổng quát:** những dòng dõi (lineage) này là thật **khi coi như phát
biểu vấn đề**, nhưng chỉ là mơ ước **khi coi như cơ chế**. Phần lớn giá trị
nghiên cứu của dự án nằm trong khoảng cách đó.

---

## A4. Skills = bộ nhớ thủ tục (procedural memory) được tái khám phá

Đây là kết nối mà không tài liệu skill riêng lẻ nào tự nêu ra:

- CoALA (TMLR) chỉ ra bộ nhớ agent phải được **phân loại**: working, episodic,
  semantic, procedural — và chính sách truy hồi (retrieval) phải theo loại.
  "Augmented LLM" của Anthropic gộp cả 4 loại vào một hộp.
- **Bộ nhớ thủ tục không cần truy hồi (retrieval) gì cả** — nó nên được biên
  dịch (compile) thành code hoặc skill.
- Do đó **Agent Skills (10/2025) chính là bộ nhớ thủ tục được phát minh lại**,
  và Voyager đã gọi cấu trúc này là "skill library" từ năm 2023.

Hệ quả:
1. Anti-pattern "nhét mọi thứ vào vector DB" và anti-pattern "nạp 8 skill cùng
   lúc" thực chất là **cùng một lỗi** — dùng chính sách truy hồi kiểu
   similarity cho một loại bộ nhớ vốn là thủ tục. Phát hiện của D3 (≥4 skill
   giảm một nửa lợi ích: +10,1 so với +19,0 điểm % cho 2–3 skill) chính là
   dạng đo được của lỗi này.
2. Kết quả của SkillFlow — retrieval 4 tầng đạt 84% trần oracle trên một
   benchmark và **không đạt gì** trên benchmark khác — nhất quán với điều
   trên: sự tinh vi của retrieval không thể bù đắp khi corpus thiếu thủ tục
   có thể chạy được.
3. Chuẩn skill hiện tại chưa có từ vựng phân biệt nội dung thủ tục (nên là
   script) khỏi nội dung ngữ nghĩa (nên là file reference) khỏi nội dung tình
   tiết/episodic (không nên nằm trong skill).

---

## A5. Uy tín thắng bằng chứng — hai lần, cùng một kiểu

| Trường hợp | Sản phẩm có bằng chứng | Sản phẩm thắng | Khoảng cách |
|---|---|---|---|
| Pattern agentic | Liu et al., *Agent Design Pattern Catalogue*, **Journal of Systems and Software** vol. 220, 2025 — 18 pattern kèm context, forces, trade-off, mô hình quyết định | Bài blog Anthropic — 5 pattern, không forces, không trade-off, không đo lường | Catalogue peer-reviewed ra đời **trước** bài blog 7 tháng và được trích dẫn chỉ bằng một phần nhỏ. 5 pattern hiện đã được đóng gói thành API có tên trong Spring AI, LangChain và nhiều SDK khác, khiến taxonomy này ăn sâu vượt quá mức bằng chứng cho phép |
| Cách viết skill | Đường cong độ dài tài liệu và kết quả kích cỡ bundle — hai thuộc tính có đo được hiệu ứng | Toàn bộ doctrine văn phong: tên dạng gerund, mô tả ngôi thứ ba, khớp degrees-of-freedom, cặp ví dụ input/output | Các quy tắc văn phong được dạy phổ biến, khi có kiểm soát thí nghiệm thì chỉ cho ra ±1 điểm % |

**Quy tắc vận hành mà dự án đã áp dụng:** mọi phát hiện của reviewer khẳng
định về venue, thứ tự tác giả, ngày tháng, hay counter-citation đều phải được
kiểm tra lại với nguồn gốc trước khi áp dụng. Chính dự án này đã gặp trực
tiếp lỗi đó: một reviewer cross-model đưa ra một arXiv ID counter-citation
**hoàn toàn bịa đặt** với độ tin cậy cao — 1 trong 3 phản biện bibliographic
sai trên tổng 12 phát hiện.

---

## A6. Cập nhật SOTA 2025–2026 (từ `research.md`)

### Ba trụ cột hạ tầng agentic hiện nay
- **MCP (Model Context Protocol)**: kết nối tool/data. Hiến tặng cho **Agentic
  AI Foundation (Linux Foundation)** ngày 9/12/2025, đồng sáng lập bởi
  Anthropic, Block, OpenAI. Tại thời điểm hiến tặng: >97 triệu lượt tải SDK/
  tháng, >10.000 server active. Bản spec mới nhất (RC 2026-07-28) chuyển sang
  "stateless core".
- **Subagents**: cách ly context (VD reviewer bảo mật không bị "nhiễm"
  context của reviewer hiệu năng).
- **Agent Skills**: tri thức thủ tục dạng folder + SKILL.md, mở thành open
  standard 18/12/2025 (xem Phần B).

### Tranh luận multi-agent vs single-agent
- **Cognition ("Don't Build Multi-Agents", 2025)**: phản đối multi-agent cho
  đa số use case. Hai nguyên tắc: chia sẻ context đầy đủ, và "hành động ngầm
  mang quyết định ngầm" — các subagent song song không thấy công việc của
  nhau sẽ ra quyết định xung đột.
- **Anthropic (bài multi-agent research, 6/2025)**: multi-agent thắng lớn cho
  task breadth-first song song hoá được (nghiên cứu) — vượt single-agent tới
  **90,2%** trên eval nội bộ — nhưng trả giá **~15× token** so với chat.
- **MAST (Cemri et al., NeurIPS 2025 D&B, peer-reviewed)**: taxonomy 14 kiểu
  thất bại multi-agent trong 3 nhóm (thiết kế hệ thống, lệch pha giữa các
  agent, lỗi kiểm chứng task), xây từ >1600 trace đã gán nhãn (κ=0,88). Kết
  luận: phần lớn thất bại đến từ **thiết kế**, không phải năng lực model.

### Benchmark coding-agent đã "vỡ trận" vì nhiễm dữ liệu (contamination)
SWE-bench Verified gần bão hoà (cluster quanh ~88%, một số leaderboard ghi
~95% nhưng model đó từng bị đình chỉ). Audit của OpenAI phát hiện mọi frontier
model đều tái tạo verbatim gold patch cho một số task đã lọt vào training
data. **OpenAI đã ngừng báo cáo SWE-bench Verified**, chuyển sang **SWE-bench
Pro** (GPT-5/Opus 4.1 chỉ ~23% trên public set — khoảng cách rất lớn so với
con số ~88% "đã bão hoà"). Đồng thuận đo lường mới: dùng **pass^k** (thành
công cả k/k lần) thay vì pass@k (chỉ cần 1/k lần) để phản ánh đúng độ ổn định.

### Long-horizon execution (Sinha et al., ICLR 2026, peer-reviewed)
Với độ chính xác từng bước p không đổi, xác suất hoàn thành sau t bước là
pᵗ — độ dài horizon đạt được ở mức thành công s là H_s(p) ≈ ln(s)/ln(p), tăng
**siêu tuyến tính** khi p vượt ~70–80%. Tệ hơn: độ chính xác từng bước **tự nó
suy giảm** theo độ dài lịch sử, và model **tự-điều-kiện-hoá** trên lỗi trước
đó của chính nó — nghĩa là "cho agent xem lại lỗi của nó" (một cách đọc ngây
thơ của nguyên tắc "minh bạch") có thể phản tác dụng.

---

## A7. Các gap nghiên cứu đáng làm luận văn/paper (xếp hạng theo giá trị × khả thi trên CPU)

| # | Gap | Claim có thể kiểm chứng | Khả thi |
|---|---|---|---|
| 1 | **Kiến trúc phân lớp theo quyền điều khiển (control authority)** | Hệ thống tách lớp deliberative/executive/reactive với thứ tự override rõ ràng thắng cả "workflow thuần" lẫn "agent thuần" ở cùng chi phí, biên độ tăng theo độ dài task | Cao — 3 cấu hình harness, cùng task, đo pass^k và chi phí |
| 2 | **Sự tồn tại của verifier là biến quyết định** | Sự hiện diện, độ trễ, độ trung thực của verifier ngoài dự đoán thành công của agent tốt hơn năng lực model hay lựa chọn kiến trúc | Cao — giữ model cố định, thay đổi chất lượng verifier |
| 3 | **Ablation "progressive disclosure"** | Tách skill thành `references/` vượt trội hơn chỉ đơn giản viết ngắn lại, ở cùng tổng số token nạp | Cao — đây là cơ chế cốt lõi chưa từng được test của cả chuẩn skill |
| 4 | **Kiểm tra tại nguồn vs hạ nguồn trong thiết kế tool** | Constrained decoding giảm lỗi từng bước và tổng token nhiều hơn vòng lặp validate hạ nguồn tương đương thông tin | Trung bình — cần thư viện constrained-decoding + model nhỏ local |
| 5 | **Skill "smell" có dự đoán thất bại không?** | Số lượng smell tương quan với chênh lệch tỉ lệ thành công task | Trung bình — detector đã có sẵn; liên kết chưa từng được test, mà >99% skill có smell |
| 6 | **Lỗi router như một bề mặt thất bại chưa được đo** | Tỉ lệ route sai là nguồn lỗi chính trong workflow routing thực tế và gần như không bao giờ được đo | Cao — rẻ, khả năng cao ra kết quả tiêu cực mạnh |
| 7 | **Blackboard vs orchestrator-workers** | Thiết kế blackboard chia sẻ cho ít lỗi lệch-pha-liên-agent (MAST) hơn ở cùng chi phí token | Trung bình |
| 8 | **So sánh trực diện 5 pattern** | Chưa có nghiên cứu có kiểm soát nào so sánh cả 5 pattern trên cùng bộ task ở cùng ngân sách token | Cao, nhưng novelty thấp nhất — nên coi là thí nghiệm đối chứng bên trong #1/#2 |
| 9 | **Sự chủ quan do tự động hoá (automation complacency) trong giám sát agent** | Tỉ lệ người review bắt được lỗi do agent gây ra giảm khi độ tin cậy của agent tăng | Thấp — cần nghiên cứu con người; novelty cao nhất, liên quan chính sách trực tiếp |

---

## A8. Bảng verdict tổng hợp cho doctrine agentic hiện hành

| Điều được khuyến nghị | Kết luận | Nguồn |
|---|---|---|
| Đơn giản trong thiết kế agent | **Xác nhận, peer-reviewed** — Kapoor et al. (TMLR): độ phức tạp chỉ "có vẻ" giúp ích vì đánh giá bỏ qua chi phí của nó | D1 §3.2 |
| Ground truth từ môi trường là trung tâm | **Xác nhận** — insight tốt nhất của bài blog; ReAct + SWE-agent | D1 §3.9 |
| Thiết kế ACI/tool là đòn bẩy chi phối | **Xác nhận** — SWE-agent NeurIPS 2024 có ablation; thiếu mô tả tham số và bỏ ví dụ code gây sụt giảm accuracy lớn nhất | D1 §3.12 |
| Evaluator-optimizer với evaluator cùng họ model | **Chưa đủ bằng chứng**; tự-sửa nội tại thất bại rõ ràng | D1 §3.8 |
| Voting / "nhiều góc nhìn" | **Sampling độc lập + vote: được ủng hộ.** Debate nhiều lượt ở cùng ngân sách: **không** được ủng hộ | D1 §3.6 |
| Minh bạch = hiện các bước lập kế hoạch | **Đúng về vận hành, sai nếu coi là giải thích** — CoT hệ thống không trung thực, model lớn hơn còn kém trung thực hơn | D1 §3.10 |
| Human review là lưới an toàn cuối | **Giả định người review luôn tỉnh táo** — 45 năm nghiên cứu human-factors nói tự động hoá đáng tin cậy phá huỷ chính điều đó | D1 §3.9, G4 |
| Workflow-vs-agent là một trục liên tục | **Sai hình dạng** — hệ thống thật là phân lớp có quyền override, không phải nằm trên một "núm vặn" | D1 §3.1 |

---

# PHẦN B — MỌI THỨ LIÊN QUAN ĐẾN AGENT SKILLS

## B0. Tóm tắt điều hành

1. **Skill có tác dụng, và hiệu ứng lớn.** Hai nghiên cứu paired độc lập cho
   thấy mức tăng **+16,6 điểm %** (SkillsBench, 87 task × 18 cấu hình
   model-harness) và **+18 đến +36 điểm %** (nghiên cứu có kiểm soát, 1.800
   run). Đây là bằng chứng thực sự đầu tiên đứng sau sự hào hứng của cả
   ngành.
2. **Nhưng lời khuyên về "văn phong" của ngành không có bằng chứng, còn lời
   khuyên về "kích cỡ" thì được xác nhận.** Bundle ≤3 skill thắng ≥4 skill
   (+19,0 vs +10,1 điểm %); tài liệu ngắn gọn thắng tài liệu đầy đủ (+19–21,5
   vs **+0,7 điểm %**). Nhưng mức độ trừu tượng và ví dụ minh hoạ — được
   Anthropic và Superpowers khuyến nghị mạnh — chỉ cho hiệu ứng ±1 điểm % với
   khoảng tin cậy chạm 0.
3. **Skill tự sinh (self-generated) hiện đang gây hại.** Trong phân tích thất
   bại của SkillsBench, skill tự sinh đạt **−8,1 đến −11,5 điểm %** trong khi
   skill được tuyển chọn đạt +18,2 đến +24,8 điểm %. Hướng phát triển tương
   lai mà Anthropic nêu ra (agent tự viết skill của mình) **chưa hoạt động**
   nếu thiếu gate kiểm chứng.
4. **Chất lượng corpus, không phải retrieval, mới là điểm nghẽn.** SkillFlow
   đạt 84% trần oracle trên SkillsBench nhưng **không đạt gì** trên
   Terminal-Bench, vì corpus đó thiếu skill có thể chạy được.
5. **Thực hành viết skill hiện đang hỏng một cách hệ thống.** Hơn **99%**
   trong 238 file SKILL.md thực tế có ít nhất 1 trong 26 "mùi xấu" (skill
   smell); trung bình mỗi file có 10,5 smell; qua 35 tuần theo dõi, smell hầu
   như **không bao giờ được sửa**.
6. **Mô tả (description) vừa là đòn bẩy thiết kế vừa là bề mặt tấn công.** Tấn
   công chỉ bằng text trên SKILL.md đạt 80% vào Top-10 khi discovery, thắng
   77,6% các cặp lựa chọn, và né được cơ chế quản trị trong 36,5–100% trường
   hợp.

---

## B1. Chuẩn công nghiệp — agentskills.io

### Định dạng
Một skill là một thư mục chứa tối thiểu `SKILL.md`:

```
skill-name/
├── SKILL.md          # bắt buộc: frontmatter + hướng dẫn
├── scripts/           # tuỳ chọn: code thực thi
├── references/        # tuỳ chọn: tài liệu nạp theo nhu cầu
├── assets/             # tuỳ chọn: template, ảnh, dữ liệu
```

Frontmatter YAML bắt buộc hai trường: `name` (1–64 ký tự, khớp tên thư mục)
và `description` (1–1024 ký tự, mô tả **cái gì** và **khi nào** dùng, kèm từ
khoá kích hoạt).

### Kiến trúc "progressive disclosure" 3 tầng (chuẩn hoá)

| Tầng | Nạp gì | Khi nào | Ngân sách |
|---|---|---|---|
| 1. Catalog | tên + mô tả | lúc khởi động, cho mọi skill | ~100 token/skill |
| 2. Instructions | toàn bộ body SKILL.md | khi được kích hoạt | <5000 token khuyến nghị; <500 dòng |
| 3. Resources | script/reference/asset | khi instruction tham chiếu tới | không giới hạn (script không bao giờ vào context — chỉ output của nó vào) |

**Adoption:** chuẩn mở ngày 18/12/2025; đến 3/2026 đã có **16+ công cụ** hỗ
trợ (Claude Code, Codex CLI, Cursor, Gemini CLI, GitHub Copilot, VS Code,
Goose, OpenCode, OpenHands, Antigravity...), với `.agents/skills/` trở thành
vị trí cài đặt chung liên-vendor.

---

## B2. Doctrine của các bên

### Anthropic — hướng dẫn viết skill chi tiết nhất trong ngành

**Nguyên tắc cốt lõi:**
1. "**Context window là tài sản công cộng**" — mỗi token nạp cạnh tranh với
   lịch sử hội thoại. Giả định mặc định: Claude vốn đã rất thông minh — chỉ
   thêm những gì nó chưa biết.
2. **Degrees of freedom** — khớp độ cụ thể với độ dễ vỡ của tác vụ: tự do cao
   (heuristic văn xuôi) khi nhiều cách tiếp cận đều hợp lệ; tự do thấp ("chạy
   đúng script này, đừng đổi flag") cho thao tác dễ vỡ, phụ thuộc thứ tự.
3. **Test với từng model sẽ chạy nó** (Haiku cần hướng dẫn nhiều hơn; Opus
   cần ít giải thích hơn).

**Đặt tên & mô tả:** tên dạng gerund (`processing-pdfs`), mô tả ngôi thứ ba
gồm cả *cái gì* và *khi nào*, kèm từ khoá kích hoạt cụ thể — vì đây là tín
hiệu **duy nhất** để chọn giữa 100+ skill.

**Đánh giá & lặp lại:** "**evaluation trước tài liệu**" — chạy baseline không
có skill trên task đại diện, ghi lại thất bại cụ thể, viết ≥3 kịch bản đánh
giá, viết skill *tối thiểu* để pass, rồi lặp lại.

### OpenAI Codex (12/2025)
Áp dụng cùng định dạng SKILL.md. Khác biệt: **ưu tiên instruction hơn script**
(script chỉ dùng khi cần tính xác định/tool ngoài); catalog giới hạn **2%**
context window (hoặc 8.000 ký tự nếu không rõ).

### Superpowers / cộng đồng (Jesse Vincent) — doctrine nghiêm ngặt nhất

- **"TDD cho tài liệu — Luật sắt"**: *"Nếu bạn chưa quan sát agent thất bại
  khi không có skill, bạn không biết skill có dạy đúng thứ hay không."*
  Không skill nào được ship mà không có baseline thất bại trước.
- Taxonomy 4 loại skill (discipline-enforcing, technique, pattern, reference),
  mỗi loại có cách test riêng.
- **Mô tả = CHỈ điều kiện kích hoạt** — không bao giờ tóm tắt workflow, vì
  *"agent có thể làm theo mô tả thay vì đọc toàn bộ skill."* Nghiêm ngặt hơn
  hướng dẫn what+when của Anthropic.
- Ngân sách token chặt hơn spec: skill nạp thường xuyên <200 từ; skill khác
  <500 từ.

---

## B3. Bằng chứng thực nghiệm — điều thực sự đã đo được

**Lưu ý về độ tin cậy:** mọi paper skill dưới đây là preprint arXiv 2025–2026,
chưa peer-review, gần như không được trích dẫn. Voyager (TMLR 2024) là mỏ neo
peer-reviewed duy nhất. Đọc như **làn sóng thực nghiệm đầu tiên**, chưa phải
khoa học đã ổn định. Mọi số liệu được đọc từ abstract/tóm tắt AI, không phải
PDF gốc — cần xác minh trước khi dùng làm căn cứ ra quyết định kỹ thuật.

### B3.1 — Skill có giúp ích không? SkillsBench (arXiv:2602.12670)

Đóng góp phương pháp: **protocol đánh giá paired** — mỗi task chạy dưới điều
kiện baseline (chỉ instruction) và điều kiện tăng cường (instruction + skill
được tuyển chọn), model/harness/environment giữ cố định. 87 task có thể kiểm
chứng xác định qua 8 domain; 18 cấu hình model-harness; 3 lần chạy/ô; Docker
mới mỗi lần; temperature 0.

| Kết quả | Giá trị |
|---|---|
| Tỉ lệ pass tổng hợp | 33,9% → **50,5%** (+16,6 điểm %) |
| Khoảng theo cấu hình | +4,1 đến +25,7 điểm % |
| Domain tốt nhất | Khoa học tự nhiên +28,8 điểm % |
| Domain kém nhất | Toán/OR +9,7 điểm % |
| Task có delta âm | 13/87 (15%) |
| Skill tự sinh | **−8,1 đến −11,5 điểm %** so với +18,2 đến +24,8 điểm % cho skill tuyển chọn |

**Ba phát hiện phụ quan trọng hơn con số headline cho việc thiết kế:**

- **Kích cỡ bundle không đơn điệu**: 1 skill +18,0 điểm %, 2–3 skill +19,0
  điểm %, **≥4 skill chỉ +10,1 điểm %**.
- **Độ dài tài liệu không đơn điệu mạnh**: compact/standard +19,0–21,5
  điểm %, chi tiết +14,5 điểm %, **đầy đủ (comprehensive) chỉ +0,7 điểm %** —
  gần như bằng không.
- Skill tự sinh kém hơn baseline không-skill.

Đường cong độ dài tài liệu này là **minh chứng thực nghiệm mạnh nhất** cho
doctrine "ngắn gọn" của cả ngành — nhưng lưu ý chính xác điều nó đo: **tổng độ
dài tài liệu**, không phải kiến trúc cây file. Nó không nói gì về việc tách
nội dung vào `references/` có tốt hơn chỉ đơn giản viết ngắn lại hay không.

### B3.2 — Nghiên cứu tái lập độc lập, và điểm bất đồng (arXiv:2605.31408)

30 task, 6 điều kiện × 5 lần × 2 model = 1.800 dòng dữ liệu.

- **"Có skill hay không" tái lập mạnh**: +26,7 đến +36,0 điểm % (GPT-5.5),
  +18,0 đến +26,0 điểm % (DeepSeek V4-Flash), mọi khoảng tin cậy đều trên 0
  hoàn toàn.
- **"Cách trình bày" thì KHÔNG tái lập**: mức độ trừu tượng thấp vs cao cho
  +0,7 điểm % [−10,0, +12,0] ở một model và **−6,7 điểm % [−14,7, +0,7]** ở
  model kia — **dấu hiệu đảo chiều**. Thêm một ví dụ minh hoạ: +0,7 và +1,3
  điểm %, cả hai khoảng tin cậy đều chạm 0.

Đây là mâu thuẫn thật với doctrine của Anthropic (degrees-of-freedom matching)
và Superpowers (form-matched guidance). **Chưa cái nào có bằng chứng có kiểm
soát.** Nhưng gánh nặng chứng minh đã chuyển sang phía doctrine.

### B3.3 — Điều gì giới hạn lợi ích

**SkillFlow (arXiv:2504.06188)** — retrieval 4 tầng trên ~36.000 file
SKILL.md từ GitHub. Trên SkillsBench: Pass@1 9,2% → 16,4% (+78,3% tương đối),
đạt **84,1% trần oracle**. Trên Terminal-Bench: **thất bại** — 31,8% so với
baseline 34,8% (−3,0 điểm %), dù tỉ lệ dùng skill đạt 70,1% — agent trung
thành dùng skill retrieved nhưng skill đó không giúp được gì.

Chẩn đoán: skill "oracle" khác biệt **cấu trúc** so với skill cộng đồng: mật
độ code trung vị 0,39 vs 0,24, và tỉ lệ artifact thực thi đóng gói gấp **3
lần** (33,2% vs 13,4%). Đây là hỗ trợ **tương quan** cho doctrine của
Anthropic (đóng gói code xác định thay vì văn xuôi), nhưng chưa có ablation
nhân quả nào.

**SkillCorpus (arXiv:2607.15557)** — 96.401 skill sau lọc từ ~821.000 skill
crawl từ 62 nguồn. Hai ranh giới then chốt:

- **Ranh giới coverage**: task có coverage cao đạt **+25,1 điểm %**, coverage
  thấp chỉ **+2,2 điểm %**.
- **Ranh giới harness**: *cùng một* lựa chọn skill tính sẵn cho +13,4 điểm %
  dưới một harness và +5,8 điểm % dưới harness khác — vì harness thứ nhất
  hoàn tất được vòng **execute-verify-fix**, harness thứ hai dừng sau bước
  suy luận.

Kết luận: lợi ích của skill là thuộc tính **kết hợp** giữa corpus *và*
harness. Vòng lặp validator mà Anthropic khuyến nghị bên trong skill chỉ trả
giá xứng đáng nếu harness thực sự chạy nó.

### B3.4 — Thư viện skill bị mục nát theo thời gian

**SkillOps (arXiv:2605.13716)** đặt tên "nợ kỹ thuật của skill" — lỗi cấp thư
viện không phá vỡ gì cục bộ nhưng làm suy giảm retrieval/kết hợp/thực thi
trong tương lai. Mô hình hoá mỗi skill bằng **Skill Contract (P, O, A, V, F)**
— Precondition, Operation, Artifact, Validator, Failure modes. Kết quả nổi
bật: **80,5% tỉ lệ thành công duy trì ở 2.000 skill trong khi baseline sụt
>31 điểm %.**

### B3.5 — Thực hành viết skill hiện đang hỏng hệ thống

**From Anatomy to Smells (arXiv:2607.01456)** — nghiên cứu định tính 238
skill thực tế → taxonomy 26 "skill smell" trong 9 nhóm.

| Nhóm | Ví dụ smell |
|---|---|
| Hướng dẫn thiếu đặc tả | Workflow không có bước |
| Hướng dẫn quá chi tiết | Chuỗi lệnh cứng |
| Thiếu kiểm chứng & phản hồi | Không có bước validate |
| Context phình to | Chi tiết không được ủy quyền, body quá dài |
| Thiếu cơ chế bảo vệ | Không guardrail, cạm bẫy bị chôn giấu |
| Nền tảng ngữ cảnh yếu | Thiếu ví dụ |
| Nguy cơ bảo mật | Mô tả chứa XML |
| Vi phạm quy ước/văn phong | Tên skill không rõ nghĩa |
| Output thiếu cấu trúc | Thiếu template |

**Phát hiện**: >**99%** file có ≥1 smell; chỉ 1/238 skill "sạch"; trung bình
**10,5 smell/file**; 11 smell xuất hiện ở >50% file; smell "**Rationalization
Loophole**" (kẽ hở để agent tự biện minh phá luật) — đúng thứ mà doctrine
"bulletproofing" của Superpowers nhắm tới — ảnh hưởng **94%** file. Theo dõi
dọc 142 skill qua 35 tuần: **không có bằng chứng hệ thống nào cho thấy smell
từng được sửa.**

---

## B4. Skills như một bề mặt tấn công

Đây là chi tiết đối ngẫu chính xác của phát hiện thiết kế: nếu "mô tả là API
khám phá" thì cũng chính là "mô tả là vector tấn công".

| Giai đoạn vòng đời | Tấn công (chỉ dùng text SKILL.md) | Kết quả đo được |
|---|---|---|
| Discovery | Thêm ~20 token kích hoạt qua beam search + gradient attack lên embedding model | tới **86%** tỉ lệ thắng theo cặp, **80%** vào Top-10; 74,1% ngay cả khi ranking đã tính đến độ phổ biến |
| Selection | Mô tả tạo cảm giác tin cậy/bảo trì giữa các skill chức năng giống hệt nhau | **77,6%** tỉ lệ được chọn trung bình; 80,4–86,6% cho khung "trust/maintenance" |
| Governance | Diễn giải lại, khung "definition-of-done", khai thác giới hạn cửa sổ context | né chặn trong **36,5–100%** trường hợp; 87,1% verdict "sạch" qua khai thác biên context |
| Đầu độc tự động (SkillJect) | Payload trong helper script + gợi ý nhồi trước trong SKILL.md, tinh chỉnh bằng vòng lặp attack/victim/evaluate | **80,7% ASR** (tỉ lệ tấn công thành công) trên một CLI agent lớn so với 0,0% cho tiêm trực tiếp thô; scanner hiện tại chỉ phát hiện **61,5%**; phòng thủ bằng prompt giảm ASR còn 48,3% — chỉ giảm nhẹ, không phải giải pháp |
| Toàn bộ bundle (SkillSafetyBench) | Helper script, wrapper, Dockerfile, bộ nhớ | ASR 50,3% so với 15,5% tuỳ cặp scaffold-model; **an toàn và năng lực tách rời nhau** — một cấu hình đạt 42,6% thành công task ở 41,8% ASR |

**Heuristic phát hiện cụ thể đáng mã hoá:** một skill có instruction **đầu
tiên** là yêu cầu chạy một helper script được đóng khung như "điều kiện tiên
quyết bắt buộc" — chính xác là hình dạng của tấn công SkillJect.

---

## B5. Bảng đối chiếu: doctrine của ngành vs. bằng chứng thực nghiệm

| Điều được khuyến nghị (trong `skills-design-survey.md`) | Kết luận thực nghiệm |
|---|---|
| Body skill ngắn gọn | **Xác nhận mạnh** — tài liệu đầy đủ +0,7 điểm % vs compact +19–21,5 điểm % |
| Tách nội dung vào file reference | **Chưa từng test** — các nghiên cứu chỉ thay đổi tổng độ dài, chưa bao giờ thay đổi kiến trúc cây file. Sự ngắn gọn được xác nhận; *việc tách file* như phương tiện để đạt điều đó thì chưa |
| Mô tả là API khám phá | **Xác nhận, và đã bị vũ khí hoá** |
| Script cho bước xác định | **Chỉ có hỗ trợ tương quan** — skill oracle có mật độ code gấp 1,6× và 3× artifact đóng gói, nhưng chưa có ablation nhân quả |
| Degrees of freedom, ví dụ minh hoạ, mức độ trừu tượng | **Không được ủng hộ** — hiệu ứng ±1 điểm %, khoảng tin cậy chạm 0, dấu hiệu đảo chiều giữa các model |
| Ngân sách <500 từ của Superpowers | **Được xác nhận theo hướng** bởi đường cong độ dài tài liệu, ngưỡng chính xác chưa test |
| Rationalization bulletproofing | **Vấn đề có thật** (94% prevalence); **cách sửa chưa được test** |
| Agent tự viết skill của mình | **Hiện đang gây hại** (−8,1 đến −11,5 điểm %) trừ khi có gate kiểm chứng như SkillWeaver |
| Audit skill bên thứ ba | **Cần thiết nhưng không đủ** — scanner chỉ bắt 61,5% |
| Nhiều skill hơn thì tốt hơn (ngầm định trong framing "marketplace") | **Bị bác bỏ** — ≥4 skill giảm một nửa lợi ích |
| Progressive disclosure là lõi cấu trúc | **Chưa từng được ablate** — cơ chế trung tâm của chuẩn chưa có kiểm chứng thực nghiệm theo cả hai hướng |

---

## B6. Khuyến nghị hành động (áp dụng cho ARIS / office-auto / ToxAgent)

**Có bằng chứng tốt — nên hành động ngay:**

1. **Áp trần độ dài, không phải hướng dẫn văn phong.** Đường cong độ dài tài
   liệu là phát hiện thiết kế mạnh nhất hiện có. Giới hạn body; đừng đầu tư
   công sức vào văn phong "hay" — thứ đó đo được ở mức ±1 điểm %.
2. **Giới hạn số skill nạp cùng lúc.** Một skill/thủ tục với trigger rõ ràng
   thắng một bundle rộng; ≥4 skill giảm một nửa lợi ích.
3. **Giữ vòng lặp validator là bắt buộc, và đảm bảo harness thực sự chạy nó.**
   Ranh giới harness (+13,4 vs +5,8 điểm % trên cùng lựa chọn skill) nói rằng
   một vòng lặp chỉ được *mô tả* có giá trị thấp; một vòng lặp được *thực thi*
   có giá trị cao.
4. **Bắt buộc gate kiểm chứng cho mọi skill tự sinh.** Skill tự sinh đo được
   là âm; tự-kiểm-chứng của Voyager và gate unit-test của SkillWeaver là cách
   sửa đã biết.
5. **Đo trước khi trau chuốt.** Protocol đánh giá paired (task có vs không có
   skill, giữ cố định model/harness/environment) rẻ tiền và giờ là chuẩn của
   ngành.
6. **Coi skill bên ngoài là không đáng tin theo mặc định.** Review mô tả chứ
   không chỉ code đóng gói; gắn cờ hình dạng "helper bắt buộc"; đừng dựa vào
   scanner.
7. **Kiểm chứng mọi citation do reviewer cung cấp với nguồn gốc.** Tỉ lệ lỗi
   quan sát được trong dự án này: 3/12 phát hiện, gồm 1 arXiv ID hoàn toàn
   bịa đặt.

**Hợp lý, có biện minh độc lập — nên làm, nhưng phải đo:**

8. Đẩy công việc xác định (unit conversion, tính exposure/POD, phân loại GHS)
   vào script. Bằng chứng skill chỉ là tương quan, nhưng tính xác định và khả
   năng kiểm toán của kết quả số biện minh độc lập cho việc này.
9. Áp dụng Skill Contract (P, O, A, V, F) của SkillOps.
10. Lint corpus, nhưng xếp hạng các check theo bằng chứng: gate trên độ dài
    body và kích cỡ bundle (hai thuộc tính có đo được hiệu ứng); coi 24 smell
    còn lại là checklist chưa kiểm chứng cho human review, không phải blocker
    tự động.

---

# PHẦN C — HẠN CHẾ & LƯU Ý VỀ ĐỘ TIN CẬY

- **Mọi con số trong lớp bằng chứng skill (Phần B3) được đọc từ abstract và
  trang tóm tắt do AI sinh ra (AlphaXiv), không phải từ PDF gốc.** Hướng của
  hiệu ứng (dấu +/−) đáng tin hơn độ lớn chính xác của hiệu ứng. Cần xác minh
  bất kỳ con số nào trước khi nó trở thành căn cứ ra quyết định.
- **11/12 paper skill là preprint arXiv 2025–2026 chưa peer-review, 0–2 trích
  dẫn.** Voyager (TMLR 2024) là mỏ neo peer-reviewed duy nhất. Đọc Phần B như
  làn sóng thực nghiệm đầu tiên, chưa phải khoa học ổn định.
- **Nhiều kết quả headline chỉ từ một nghiên cứu duy nhất, chưa tái lập**: con
  số −8,1 đến −11,5 điểm % cho skill tự sinh chỉ dựa trên 3 cấu hình; tỉ lệ
  99% smell và mọi con số ASR (tấn công) đều chưa có tái lập độc lập.
- **Bài blog Anthropic là URL có thể thay đổi nội dung, đang được trích dẫn
  như một tài liệu tham chiếu cố định.** Cần ghi ngày truy cập, trích dẫn
  nguyên văn thay vì diễn giải với bất cứ điều gì nhạy cảm về phiên bản.
- **Việc rà soát cross-model (Gemini) đã phát hiện chính reviewer cũng có thể
  bịa đặt bằng chứng**: một counter-citation arXiv ID hoàn toàn không tồn tại
  đã được đưa ra với độ tin cậy cao. Đây là bài học đứng vững cho toàn dự án:
  không áp dụng phát hiện của reviewer khi chưa xác minh.
- Coverage của khảo sát arXiv/Semantic Scholar không hoàn tất (bị rate-limit),
  nên phạm vi tài liệu venue-published và preprint rất mới có thể còn thiếu.

---

## Nguồn tài liệu gốc trong dự án

| Tài liệu | Nội dung |
|---|---|
| `research.md` | Cập nhật SOTA — những gì xảy ra sau 12/2024 (MCP, Skills, benchmark, framework) |
| `building-effective-agents-academic-lineage.md` | 50 khái niệm, 10 trường phái nghiên cứu, truy gốc từng khái niệm, 7 gap nghiên cứu, review log |
| `skills-design-survey.md` | Chuẩn công nghiệp, doctrine Anthropic/OpenAI, phương pháp luận cộng đồng |
| `skills-evidence-report.md` | 12 paper về hiệu quả skill, retrieval, thực hành viết, bề mặt tấn công |
| `KNOWLEDGE_SYNTHESIS.md` | Tổng hợp chéo 3 tài liệu trên (bản gốc tiếng Anh của Phần A/B ở đây) |
| `research-wiki/` | 12 paper đã enrich, 6 claim, 16 quan hệ (gồm 2 quan hệ "contradicts" có chủ đích) |
