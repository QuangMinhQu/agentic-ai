# Danh mục thuật ngữ & khái niệm Agentic AI — kèm phát hiện nghiên cứu

**Ngày:** 2026-07-29 · **Mục đích:** Tài liệu trình bày — liệt kê mọi thuật ngữ/khái
niệm liên quan đến agentic mà dự án đã nghiên cứu, và với từng khái niệm: nó là gì,
nó đến từ đâu, và **chúng ta đã research ra những gì**.

**Nguồn:** tổng hợp từ `building-effective-agents-academic-lineage.md` (truy gốc
50 khái niệm, 10 trường phái) và `BAO_CAO_TONG_HOP_VI.md` (báo cáo tổng hợp toàn dự án).

**Nhãn độ tin cậy dùng trong tài liệu:**

| Nhãn | Ý nghĩa |
|---|---|
| `[CANON]` | Công trình kinh điển tiền-LLM, hàng thập kỷ trích dẫn |
| `[PR]` | Peer-reviewed tại venue uy tín (ICLR/NeurIPS/ICML/CHI/TMLR/JSS…) |
| `[PP]` | Preprint arXiv, chưa được chấp nhận — độ tin cậy thấp |
| `[IND]` | Blog/tài liệu vendor — bằng chứng thực hành, không phải học thuật |

---

## Mục lục

1. [Nhóm 1 — Khái niệm nền tảng](#nhóm-1--khái-niệm-nền-tảng)
2. [Nhóm 2 — Năm workflow pattern](#nhóm-2--năm-workflow-pattern)
3. [Nhóm 3 — Agent tự hành (autonomous agent)](#nhóm-3--agent-tự-hành)
4. [Nhóm 4 — Ba nguyên tắc thiết kế & ACI](#nhóm-4--ba-nguyên-tắc-thiết-kế--aci)
5. [Nhóm 5 — Bộ nhớ agent](#nhóm-5--bộ-nhớ-agent)
6. [Nhóm 6 — Đo lường & đánh giá](#nhóm-6--đo-lường--đánh-giá)
7. [Nhóm 7 — Multi-agent](#nhóm-7--multi-agent)
8. [Nhóm 8 — Agent Skills](#nhóm-8--agent-skills)
9. [Nhóm 9 — Bốn phát hiện xuyên suốt của dự án](#nhóm-9--bốn-phát-hiện-xuyên-suốt-của-dự-án)

---

# Nhóm 1 — Khái niệm nền tảng

## 1.1. Hệ agentic (Agentic system)

**Định nghĩa:** Thuật ngữ ô (umbrella term) của Anthropic gộp chung mọi hệ thống
dùng LLM có tool/vòng lặp — bao gồm cả workflow lẫn agent.

**Nguồn gốc:** Blog *Building Effective Agents* (Schluntz & Zhang, Anthropic, 12/2024).
Tổ tiên học thuật: Wooldridge & Jennings 1995 `[CANON]` (weak agency = autonomy +
social ability + reactivity + pro-activeness); Franklin & Graesser 1997 `[CANON]`.

**Chúng ta đã research ra:**
- Định nghĩa của Anthropic chỉ giữ lại **vế autonomy** của weak agency, bỏ 3 vế còn lại
  — "hữu dụng vận hành nhưng mỏng về học thuật", là phép chiếu 1 chiều (ai điều khiển
  control flow) của một không gian mà nghiên cứu MAS coi là ≥4 chiều.
- **Có xung đột taxonomy đang tồn tại song song**: Sapkota et al. (*Information Fusion*
  2025 `[PR]`) vẽ ranh giới khác hẳn — "AI Agent" của họ ≈ "agent" của Anthropic, còn
  "Agentic AI" của họ ≈ "orchestrator-workers workflow" của Anthropic. Hai taxonomy
  không tương thích đều đang được dùng rộng rãi → **mọi bài viết dùng thuật ngữ này
  đều phải tự định nghĩa lại**.
- Bài blog nguồn là **tài liệu 0 số liệu thực nghiệm** nhưng đã trở thành taxonomy
  được trích dẫn nhiều nhất ngành — bản thân điều này là một phát hiện (xem 9.3).

## 1.2. Workflow

**Định nghĩa:** Hệ thống trong đó LLM và tool được điều phối qua **đường code định
sẵn** (predefined code paths) — con người quyết định control flow.

**Nguồn gốc:** Đối lập deliberative/reactive trong robotics thập niên 1980 `[CANON]`;
catalogue *Workflow Patterns* của van der Aalst et al. 2003 `[CANON]`.

**Chúng ta đã research ra:**
- 5 workflow pattern của Anthropic đã được **lập catalogue và phân tích hình thức
  từ hơn 20 năm trước** (van der Aalst 2003; Hohpe & Woolf 2003) kèm tài liệu
  trade-off mà bài blog thiếu.
- Ngữ nghĩa thực thi của mọi workflow pattern thực chất là **máy trạng thái** —
  xem mục 9.4 (Statecharts, Petri nets).

## 1.3. Agent

**Định nghĩa:** Hệ thống trong đó LLM **tự định hướng quy trình và việc dùng tool
của chính nó**, giữ quyền kiểm soát cách hoàn thành nhiệm vụ.

**Nguồn gốc:** Như 1.1; thêm khung percept→actuator của Russell & Norvig `[CANON]`.

**Chúng ta đã research ra:**
- Theo tiêu chí Franklin & Graesser (agent theo đuổi *agenda của chính nó*), "agent"
  của Anthropic chỉ ở mức **borderline** — agenda do người dùng cấp, không tự sinh.
- Cái thực sự phân biệt agent hoạt động tốt không phải mức autonomy mà là **có bộ
  kiểm chứng ngoài hay không** (xem 3.2 và 9.1).

## 1.4. Trục workflow ↔ agent — và vì sao nó "sai hình dạng"

**Định nghĩa:** Cách Anthropic trình bày: workflow và agent nằm trên một phổ liên
tục, người thiết kế chọn một điểm ("núm vặn autonomy").

**Nguồn gốc:** Đây là **bản chạy lại của cuộc tranh luận deliberative-vs-reactive**
cuối thập niên 1980: Brooks 1986 (subsumption architecture) `[CANON]` vs. planning
cổ điển — đã được giải quyết bởi Gat 1998, *On Three-Layer Architectures* `[CANON]`.

**Chúng ta đã research ra:**
- **Đây là thiếu sót quan trọng nhất của bài blog.** Robotics đã kết luận 30 năm
  trước: câu trả lời không phải chọn một điểm trên phổ, mà là **kiến trúc phân lớp
  lai (hybrid)** — lớp deliberative (kế hoạch), lớp executive (vòng tool + retry),
  lớp reactive (hook, guardrail, hard stop) **cùng tồn tại đồng thời**.
- Coding agent hiện đại **đã ngầm triển khai đúng kiến trúc 3 lớp** (plan/todo =
  deliberative; tool loop = executive; hooks/hard stops = reactive) nhưng không có
  từ vựng để gọi tên, nên mỗi người tự phát minh lại tuỳ tiện.
- Sau cross-model review, luận điểm được **tinh chỉnh**: phép loại suy 3 lớp không
  chuyển giao được ở khía cạnh *time-scale* (mọi thứ đều chạy trên cùng engine sinh
  token), nhưng chuyển giao được ở khía cạnh **quyền điều khiển (control authority)**
  — lớp nào được override lớp nào. Đây là **gap nghiên cứu số 1 của dự án (G1)**:
  hệ tách 3 lớp với thứ tự override tường minh được dự đoán thắng cả "workflow
  thuần" lẫn "agent thuần" ở cùng chi phí.

## 1.5. Augmented LLM

**Định nghĩa:** Khối xây dựng cơ bản theo Anthropic: LLM + retrieval + tools + memory;
model tự sinh truy vấn tìm kiếm, tự chọn tool, tự quyết giữ gì trong bộ nhớ.

**Nguồn gốc:** Hợp nhất của 3 truyền thống riêng biệt — Retrieval: RAG (Lewis et al.,
NeurIPS 2020 `[PR]`); Tools: MRKL `[PP]`, Toolformer (NeurIPS 2023 `[PR]`), **ReAct**
(ICLR 2023 oral `[PR]`); Memory: Generative Agents (UIST 2023 `[PR]`), MemGPT `[PP]`,
CoALA (TMLR `[PR]`).

**Chúng ta đã research ra:**
- **ReAct là citation chịu tải lớn nhất của toàn bài blog — và bài blog không hề
  trích dẫn nó.** Cơ chế xen kẽ suy nghĩ/hành động của ReAct chính là thuật toán
  đứng sau augmented LLM.
- Lỗi cấu trúc chính: **"memory" bị coi là một hộp duy nhất** trong khi CoALA chỉ ra
  bộ nhớ phải được phân loại (chi tiết ở Nhóm 5). Việc gộp này chính là nguồn của
  anti-pattern "nhét mọi thứ vào vector DB".

## 1.6. MCP (Model Context Protocol)

**Định nghĩa:** Giao thức chuẩn mở kết nối agent với tool/dữ liệu bên thứ ba —
"integration substrate" của hệ agentic.

**Nguồn gốc:** Giao thức công nghiệp 2024, **không có tổ tiên học thuật trực tiếp**;
họ hàng gần nhất là chuẩn giao tiếp agent FIPA `[CANON]` và registry SOA
(UDDI/WSDL) `[CANON]`.

**Chúng ta đã research ra:**
- Đã được hiến tặng cho **Agentic AI Foundation (Linux Foundation)** ngày 9/12/2025
  (đồng sáng lập: Anthropic, Block, OpenAI). Tại thời điểm hiến tặng: >97 triệu lượt
  tải SDK/tháng, >10.000 server active.
- Spec mới nhất (RC 2026-07-28) chuyển sang kiến trúc "**stateless core**".
- Cùng Subagents và Agent Skills, MCP là 1 trong **3 trụ cột hạ tầng agentic** hiện nay.

## 1.7. Subagent & cách ly context (context isolation)

**Định nghĩa:** Agent con được sinh ra với context window riêng, cách ly khỏi hội
thoại chính — ví dụ: reviewer bảo mật không bị "nhiễm" context của reviewer hiệu năng.

**Chúng ta đã research ra:**
- Là trụ cột hạ tầng thứ hai (sau MCP). Mặt trái được Cognition chỉ ra: subagent song
  song **không thấy công việc của nhau** sẽ ra quyết định xung đột ngầm (xem 7.2).
- Cách ly context còn được biện minh bởi kết quả **self-conditioning** (mục 3.6):
  giữ lỗi cũ trong context làm tăng tỉ lệ lỗi — cách ly và dọn context là biện pháp
  đối phó trực tiếp.

## 1.8. Agent Skills

**Định nghĩa:** Tri thức thủ tục đóng gói dạng thư mục (`SKILL.md` + scripts +
references + assets), agent tự khám phá và nạp theo nhu cầu.

**Nguồn gốc:** Anthropic 10/2025, mở thành chuẩn open (agentskills.io) 18/12/2025.
Tổ tiên học thuật trực tiếp: **skill library của Voyager** (Wang et al., TMLR 2024
`[PR]`) và bộ nhớ thủ tục trong CoALA.

**Chúng ta đã research ra:** Toàn bộ Nhóm 8; kết luận trung tâm: **Skills = bộ nhớ
thủ tục (procedural memory) được tái phát minh** — xem 5.2.

---

# Nhóm 2 — Năm workflow pattern

## 2.1. Prompt chaining (chuỗi prompt) + programmatic gate

**Định nghĩa:** Phân rã task thành các bước tuần tự cố định, mỗi lời gọi LLM xử lý
output của bước trước; giữa các bước có thể đặt **gate kiểm tra bằng code**.

**Nguồn gốc:** **AI Chains (Wu, Terry & Cai, CHI 2022 `[PR]`) — bài báo đã *đặt tên*
pattern này 2,5 năm trước bài blog**, kèm user study. Phía reasoning: Chain-of-Thought
(NeurIPS 2022 `[PR]`), Least-to-Most (ICLR 2023 `[PR]`), Decomposed Prompting (ICLR
2023 `[PR]`). Phía kiến trúc phần mềm: pipes-and-filters, van der Aalst 2003 `[CANON]`
(gate = pattern *Exclusive Choice* với predicate kiểm tra).

**Chúng ta đã research ra:**
- **Pattern được xác lập tốt nhất trong 5 pattern.** CHI 2022 còn chứng minh claim
  *mạnh hơn* Anthropic: chaining cải thiện cả transparency, controllability,
  debuggability — vì output trung gian trở nên kiểm tra được, unit-test được.
- Điều bị mất khi Anthropic đóng khung lại: **chiều human-in-the-loop** vốn là động
  lực của công trình gốc.

## 2.2. Routing (định tuyến) + cost routing

**Định nghĩa:** Phân loại input rồi phái đến task/prompt chuyên biệt hạ nguồn;
biến thể cost routing: câu dễ → model nhỏ, câu khó → model lớn.

**Nguồn gốc:** **Mixture-of-Experts (Jacobs, Jordan, Nowlan & Hinton 1991 `[CANON]`)**
— dòng dõi sạch và lâu đời nhất trong tài liệu; Sparsely-Gated MoE (ICLR 2017 `[PR]`);
**Content-Based Router** (Hohpe & Woolf 2003 `[CANON]`). LLM-era: FrugalGPT `[PP]`,
RouteLLM `[PP]`.

**Chúng ta đã research ra:**
- **Cơ chế bị đánh mất:** trong MoE, gate và expert được huấn luyện **đồng thời** —
  expert chuyên môn hoá *vì* gate route đến nó. Phiên bản LLM là một prompt phân loại
  zero-shot **không hiệu chỉnh**, đặt trước các prompt hạ nguồn viết tay riêng biệt —
  không có vòng đồng thích ứng nào.
- Điều kiện tiên quyết Anthropic nêu ("khi phân loại có thể làm chính xác") là **tuần
  hoàn (circular)** — chính nó là toàn bộ độ khó, và bài blog không cho phương pháp
  nào để xác lập nó.
- **Tỉ lệ route sai (misroute rate) là nguồn lỗi chính và gần như không bao giờ được
  đo** trong thực tế — một misroute là thất bại không phục hồi được vì prompt hạ nguồn
  sẽ tự tin trả lời sai loại câu hỏi. Đây là **gap nghiên cứu G5**.
- Văn liệu phân biệt 2 cơ chế Anthropic gộp làm một: **routing** (quyết định 1 lần
  từ đầu) vs **cascading** (tuần tự, leo thang khi confidence thấp — có fallback).
  Con số tiết kiệm chi phí 30–85% chỉ là số vendor tự báo `[IND]`, chưa có so sánh
  học thuật đối đầu nào.

## 2.3. Parallelization — Sectioning (chia mảnh)

**Định nghĩa:** Chia task thành các mảnh con **độc lập**, chạy song song, tổng hợp
kết quả; biến thể guardrail: một instance trả lời, một instance khác sàng lọc.

**Nguồn gốc:** MapReduce (OSDI 2004 `[CANON]`); **Scatter-Gather** và *Message
Filter* (Hohpe & Woolf 2003 `[CANON]`); Parallel Split/Synchronization (van der
Aalst `[CANON]`).

**Chúng ta đã research ra:**
- **Giả định độc lập giữa các mảnh là toàn bộ ván bài** — được kế thừa mà không hề
  kiểm tra; van der Aalst đã ghi chép chính xác khi nào nó đổ vỡ.
- Guardrail-by-sectioning nay là thực hành sản xuất chuẩn (Llama Guard, NeMo
  Guardrails, Constitutional Classifiers) nhưng văn liệu về **đảm bảo hình thức**
  cho guardrail mới ở giai đoạn preprint.

## 2.4. Parallelization — Voting (bỏ phiếu) & self-consistency & debate

**Định nghĩa:** Chạy cùng một task nhiều lần lấy output đa dạng rồi biểu quyết.

**Nguồn gốc:** Lý thuyết ensemble (Dietterich, MCS 2000 `[CANON]`): ensemble chỉ giúp
khi các bộ học **chính xác VÀ đa dạng**. LLM-era: **Self-Consistency** (ICLR 2023
`[PR]`); Multiagent Debate (ICML 2024 `[PR]`).

**Chúng ta đã research ra — kết quả tách đôi rất quan trọng:**
- **Sampling độc lập + majority vote: ĐƯỢC ủng hộ** `[PR]` (self-consistency).
- **Debate nhiều lượt ở cùng ngân sách compute: KHÔNG được ủng hộ** — Smit et al.
  (ICML 2024 `[PR]`) cho thấy debate không thắng self-consistency/ensembling một cách
  đáng tin, lại nhạy hyperparameter hơn hẳn. Câu "nhiều góc nhìn cho kết quả tự tin
  hơn" của Anthropic chính là claim không tái lập được ở ngân sách cố định.
- Chế độ thất bại không được nhắc: **các mẫu từ cùng một model ở cùng temperature có
  lỗi tương quan** — chính tiền đề đa dạng làm voting hoạt động là tiền đề ít được
  thoả mãn nhất ở đây (Dietterich 2000 đã biết từ trước).
- Cả hai biến thể đều **tăng chi phí tuyến tính theo k** và bài blog không có caveat
  chi phí nào.

## 2.5. Orchestrator-workers (điều phối viên – thợ)

**Định nghĩa:** Một LLM trung tâm phân rã task **động** (không định trước), giao cho
các worker, rồi tổng hợp.

**Nguồn gốc:** Pattern có tổ tiên sâu nhất, 4 trường phái hội tụ —
**Contract Net (Smith 1980 `[CANON]`)**: manager thông báo task → contractor đấu thầu
→ trao thầu → có thể subcontract đệ quy; **Hearsay-II/Blackboard (1980 `[CANON]`)**:
bộ nhớ chung, không cần orchestrator trung tâm; **Feudal RL (Dayan & Hinton 1992
`[CANON]`)**; Options framework (Sutton, Precup & Singh 1999 `[CANON]`). LLM-era:
HuggingGPT (NeurIPS 2023 `[PR]`), AutoGen (COLM 2024 `[PR]`), MetaGPT (ICLR 2024
`[PR]`), CAMEL (NeurIPS 2023 `[PR]`).

**Chúng ta đã research ra — phát hiện lineage mạnh nhất của dự án:**
- Đây là **pattern năm 1980 với công thức hoá RL năm 1992, được trình bày lại năm
  2024 mà thiếu cả 3 thứ**: ngữ nghĩa đàm phán, ngữ nghĩa kết thúc, và văn liệu về
  thất bại phối hợp.
- **Cơ chế bị đánh mất #1 — đấu thầu như một cơ chế khám phá năng lực:** manager của
  Contract Net *không cần biết* worker nào giỏi — bid tự bộc lộ điều đó. Orchestrator
  LLM phải *đoán* năng lực worker từ prompt và không có cơ chế nào sửa một dự đoán sai.
- **Cơ chế bị đánh mất #2 — reward hiding của Feudal RL:** worker chỉ bị đánh giá
  trên subgoal của nó. Bản sao LLM (subagent chỉ được đánh giá theo brief) chính là
  thuộc tính sinh ra lỗi "inter-agent misalignment" của MAST khi brief sai — và không
  ai thiết kế cho tình huống đó một cách tường minh.
- Phản chứng thực nghiệm: **MAST (NeurIPS 2025 D&B `[PR]`)** — xem 7.1.

## 2.6. Evaluator-optimizer (vòng lặp sinh – đánh giá)

**Định nghĩa:** Một LLM sinh, một LLM đánh giá, lặp cho đến khi đạt.

**Nguồn gốc:** Generate-and-test, actor-critic `[CANON]`; **verification asymmetry**
(kiểm chứng rẻ hơn tạo sinh) — Lightman et al., *Let's Verify Step by Step* (ICLR 2024
`[PR]`). LLM-era: Self-Refine, Reflexion (NeurIPS 2023 `[PR]`), CRITIC (ICLR 2024
`[PR]`), LLM-as-a-Judge (Zheng et al., NeurIPS 2023 `[PR]`).

**Chúng ta đã research ra — bảng 3 chế độ (R1/R2/R3), điểm phân kỳ sắc nhất giữa
bài blog và văn liệu:**

| Chế độ | Nguồn feedback | Bằng chứng |
|---|---|---|
| **R1 — nội tại** | Cùng model, cùng context, "giờ kiểm tra lại đi" | **THẤT BẠI** — Huang et al. (ICLR 2024 `[PR]`): tự-sửa nội tại không cải thiện mà thường làm suy giảm reasoning; gain trước đó đến từ oracle label |
| **R2 — evaluator gọi riêng, cùng họ model** | Lời gọi LLM thứ hai với prompt evaluator. **Đây chính là sơ đồ Anthropic vẽ** | **Chưa đủ bằng chứng** — kế thừa mọi pathology của LLM-as-judge: position bias, verbosity bias, và **self-enhancement bias** (cắn đau nhất khi generator/evaluator cùng họ) |
| **R3 — verifier ngoại sinh** | Bộ test, compiler, tool, tài liệu truy hồi, model khác họ, con người | **HOẠT ĐỘNG** — CRITIC, Lightman, và toàn bộ kết quả coding-agent |

- Điều kiện Anthropic nêu ("LLM có thể cung cấp feedback như vậy") là **claim năng
  lực**, trong khi bằng chứng đòi **claim grounding**: giá trị của vòng lặp tỉ lệ với
  phần feedback đến từ **bên ngoài** bộ sinh.
- Ví dụ của chính Anthropic tự phản lại nhau: dịch văn học là trường hợp **yếu nhất**
  (tiêu chí = gu, evaluator cùng họ = R2), coding là mạnh nhất (R3) — bài blog nói
  điều này ở chỗ khác (C43) mà không nhận ra cùng nguyên tắc hạ bệ ví dụ kia.

---

# Nhóm 3 — Agent tự hành

## 3.1. Ground truth từ môi trường (environmental ground truth)

**Định nghĩa:** Ở mỗi bước, agent phải thu tín hiệu thật từ môi trường (kết quả tool
call, output thực thi code) để đánh giá tiến độ.

**Nguồn gốc:** Symbol-grounding problem (Harnad 1990 `[CANON]`); vòng sense-act;
feedback reward/transition của RL `[CANON]`. LLM-era: **ReAct (ICLR 2023 `[PR]`)** là
thuật toán; SWE-agent (NeurIPS 2024 `[PR]`) chứng minh chất lượng feedback môi trường
là đòn bẩy hiệu năng bậc nhất.

**Chúng ta đã research ra:**
- Đây là **insight đúng nhất của bài blog** — nhưng bài blog phát biểu nó **3 lần ở
  3 chỗ khác nhau mà không bao giờ gọi tên thành một nguyên tắc** (C32 + C43 +
  evaluator-optimizer). Gọi tên nó thành một nguyên tắc thống nhất chính là **gap
  G2** và là phát hiện trung tâm của dự án (xem 9.1).

## 3.2. Verifier (bộ kiểm chứng) & verification asymmetry

**Định nghĩa:** Bất kỳ nguồn phản hồi nào **bên ngoài bộ sinh**: bộ test, compiler,
type checker, tool, model khác họ, con người. Verification asymmetry = kiểm chứng
một lời giải thường rẻ hơn nhiều so với tạo ra nó.

**Chúng ta đã research ra:**
- **"Có verifier ngoài hay không" là biến số dự đoán mạnh nhất cho mọi thứ** — xuyên
  qua evaluator-optimizer (R3 thắng), domain fit (coding thắng vì compiler+test là
  verifier miễn phí), skill library (gate của Voyager), harness design (+13,4 vs
  +5,8 điểm %). Chi tiết đầy đủ ở 9.1.
- Gap G2 phát biểu dạng kiểm chứng được: *sự hiện diện, độ trễ, độ trung thực của
  verifier ngoài dự đoán thành công của agent tốt hơn năng lực model hay lựa chọn
  kiến trúc* — CPU-feasible: giữ model cố định, thay đổi chất lượng verifier.

## 3.3. Human checkpoint & các mức tự động hoá (levels of automation)

**Định nghĩa:** Điểm dừng để con người duyệt tại các mốc hoặc khi bị chặn.

**Nguồn gốc:** Đối tượng nghiên cứu **45 năm tuổi** của HCI mà bài blog không trích:
Sheridan & Verplank 1978 `[CANON]` — 10 mức tự động hoá gốc; Parasuraman, Sheridan &
Wickens 2000 `[CANON]` — tự động hoá áp **độc lập cho 4 giai đoạn** (thu thập thông
tin / phân tích / chọn quyết định / thực thi hành động); Horvitz, CHI 1999 `[CANON]`
— khi nào hệ thống nên hành động vs. nên hỏi, trả lời bằng expected utility.

**Chúng ta đã research ra:**
- **"Một núm vặn autonomy duy nhất là mô hình sai"** — một agent thiết kế tốt có thể
  hoàn toàn tự động ở khâu thu thập thông tin và hoàn toàn thủ công ở khâu thực thi.
- Anthropic đặt câu hỏi (khi nào cần checkpoint) mà **không cho tiêu chí**; Horvitz
  đã cho tiêu chí từ 1999.
- Bản cập nhật LLM-era: *Levels of Autonomy for AI Agents* (arXiv 2506.12469 `[PP]`)
  — 5 mức theo **vai trò của người dùng**: operator → collaborator → consultant →
  approver → observer; mức autonomy là quyết định thiết kế **tách rời khỏi năng lực**.

## 3.4. Automation complacency (sự chủ quan do tự động hoá)

**Định nghĩa:** Người giám sát một hệ tự động **đáng tin cậy** dần mất khả năng phát
hiện khi nó thất bại (out-of-the-loop performance problem).

**Nguồn gốc:** Văn liệu human-factors 45 năm `[CANON]`.

**Chúng ta đã research ra:**
- Đây là quả bom dưới nguyên tắc "human review là lưới an toàn cuối" (C45): nguyên
  tắc đó **giả định người review luôn tỉnh táo và đủ năng lực**, trong khi văn liệu
  nói tự động hoá đáng tin cậy **phá huỷ có hệ thống chính hai điều đó**.
- **Chưa được xử lý ở bất kỳ đâu trong văn liệu agent** mà dự án khảo sát → gap G4
  (novelty cao nhất, liên quan chính sách trực tiếp, nhưng cần nghiên cứu con người).

## 3.5. Stopping condition (điều kiện dừng)

**Định nghĩa:** Giới hạn để giữ quyền kiểm soát (VD: max iterations).

**Nguồn gốc:** **Options framework (Sutton, Precup & Singh 1999 `[CANON]`)** — một
option = ⟨tập khởi đầu, policy, **điều kiện kết thúc β**⟩: điều kiện kết thúc là
**đối tượng thiết kế bậc nhất** có ngữ nghĩa hình thức.

**Chúng ta đã research ra:** C34 của Anthropic chính là β của options framework ở
dạng thiếu đặc tả; chưa có công trình LLM-era nào lấp gap này (ô trống trong bảng
tra cứu §6 của tài liệu lineage).

## 3.6. Compounding errors & thực thi dài hạn (long-horizon execution) & self-conditioning

**Định nghĩa:** Lỗi tích luỹ qua nhiều bước tự hành; long-horizon = khả năng duy trì
độ chính xác qua chuỗi bước dài.

**Nguồn gốc/bằng chứng:** Sinha et al., *The Illusion of Diminishing Returns* (**ICLR
2026 `[PR]`**).

**Chúng ta đã research ra — thực tế còn TỆ HƠN bài blog nói:**
- Với per-step accuracy p không đổi: xác suất hoàn thành t bước = pᵗ; horizon đạt
  được ở mức thành công s là H_s(p) ≈ ln(s)/ln(p) — **siêu tuyến tính theo p** khi
  p vượt ~70–80% (cải thiện nhỏ ở p cao mua được horizon rất dài).
- Thất bại trên task đơn giản kéo dài là **thất bại thực thi, không phải reasoning**
  (cô lập được bằng cách cấp sẵn plan và kiến thức).
- **Per-step accuracy tự nó suy giảm theo độ dài lịch sử** — đường cong thật tệ hơn pᵗ.
- **Self-conditioning:** model dễ lỗi hơn khi context chứa **lỗi trước đó của chính
  nó** → "cho agent xem lại lỗi của nó" (cách đọc ngây thơ của transparency) **phản
  tác dụng**; biện minh trực tiếp cho compaction, context isolation, error-scrubbing.

## 3.7. Sandbox & guardrails

**Định nghĩa:** Môi trường thử nghiệm cách ly + các lớp chặn/lọc input-output.

**Nguồn gốc:** Defence in depth; mô hình Swiss cheese (Reason 1990) `[CANON]`;
runtime verification `[CANON]`. LLM-era: Llama Guard, NeMo Guardrails (rails cho
input/dialog/retrieval/execution/output), Constitutional Classifiers `[IND]`/`[PP]`.

**Chúng ta đã research ra:** Thực hành sản xuất đã chuẩn hoá, nhưng công trình về
**đảm bảo hình thức** cho guardrail mới chỉ ở mức preprint (2026-07).

---

# Nhóm 4 — Ba nguyên tắc thiết kế & ACI

## 4.1. Simplicity (tính đơn giản)

**Định nghĩa:** Tìm giải pháp đơn giản nhất; chỉ thêm phức tạp khi chứng minh được
cải thiện.

**Nguồn gốc:** Không phải ý tưởng AI — là ý tưởng SE/ML-ops: *Hidden Technical Debt
in ML Systems* (NIPS 2015 `[PR]`); cảnh báo lạm dụng pattern của GoF 1994 `[CANON]`.

**Chúng ta đã research ra:**
- **Claim được ủng hộ tốt nhất trong toàn bài blog.** Kapoor et al., *AI Agents That
  Matter* (TMLR `[PR]`) xác nhận độc lập kèm **cơ chế**: độ phức tạp "có vẻ" giúp ích
  vì benchmark chỉ đo accuracy mà bỏ qua chi phí; baseline đơn giản tune kỹ bắt kịp
  hoặc thắng kiến trúc cầu kỳ ở một phần nhỏ chi phí.
- Nuance bài blog bỏ sót: "đơn giản nhất" là **tương đối theo mục tiêu** (nhà phát
  triển model vs. nhà phát triển ứng dụng có hàm mục tiêu khác nhau), không tuyệt đối.

## 4.2. Transparency (minh bạch) & độ trung thực của Chain-of-Thought

**Định nghĩa:** Anthropic: "ưu tiên minh bạch bằng cách hiện tường minh các bước
lập kế hoạch của agent".

**Nguồn gốc phản biện:** Turpin et al. (NeurIPS 2023 `[PR]`); Lanham et al. (Anthropic
2023 `[IND]``[PP]`).

**Chúng ta đã research ra — nguyên tắc yếu nhất trong 3 nguyên tắc:**
- Claim này **gộp lẫn hai thứ**: *hiển thị* kế hoạch và kế hoạch *là lý do thật* của
  hành vi. Văn liệu faithfulness nói chúng tách rời: CoT **hệ thống không trung thực**
  (inject bias đổi câu trả lời nhưng lời giải thích không bao giờ nhắc đến bias);
  và — phát hiện khó chịu — **model càng lớn càng KÉM trung thực** trên đa số task.
- Phát biểu lại trung thực: hiện các bước lập kế hoạch **vì oversight và
  debuggability** (luận cứ AI Chains, CHI 2022 `[PR]`), **không phải vì chúng giải
  thích model**.
- Tương tác xấu với self-conditioning (3.6): giữ trace các bước cũ trong context
  chính là điều kiện làm tăng tỉ lệ lỗi từng bước.

## 4.3. ACI (Agent-Computer Interface)

**Định nghĩa:** Giao diện agent–máy tính: thiết kế tool, tài liệu tool, format
tương tác — được chăm chút như (hoặc hơn) prompt chính.

**Nguồn gốc:** User-centred design với người dùng phi-nhân: affordances (Gibson 1979),
Norman 1988 `[CANON]`; Reason 1990 (thiết kế chịu lỗi thắng lời nhắc "hãy cẩn thận")
`[CANON]`. LLM-era anchor: **SWE-agent (NeurIPS 2024 `[PR]`)** — "LM agent là một
lớp end-user mới, xứng đáng có giao diện được thiết kế riêng".

**Chúng ta đã research ra:**
- **Được ủng hộ mạnh, có ablation:** SWE-agent chứng minh thiết kế giao diện — không
  phải prompt, không phải model — là đòn bẩy hiệu năng chi phối.
- Bằng chứng định lượng về tài liệu tool: **thiếu/sai mô tả tham số gây hại hơn
  thiếu mô tả hàm**, và **bỏ ví dụ code khỏi tài liệu gây sụt accuracy đơn lẻ lớn
  nhất** từng quan sát (0,66–0,82 → 0,22–0,39 trong một nghiên cứu có kiểm soát
  `[PP]` — số cần xác minh lại từ bản gốc trước khi trích).
- ToolLLM (ICLR 2024 `[PR]`): tài liệu tool trung bình ~2.530 token, phần lớn là
  nhiễu làm suy giảm retrieval và selection.

## 4.4. Poka-yoke, kiểm tra tại nguồn vs hạ nguồn, và constrained decoding

**Định nghĩa:** Poka-yoke (Shingo 1986 `[CANON]`, Toyota) = **kiểm tra tại nguồn
(source inspection)**: làm cho lỗi **bất khả thi ngay lúc tạo ra**, không phải phát
hiện ở hạ nguồn. Anthropic mượn từ này cho thiết kế tool (VD: bắt buộc absolute path).

**Chúng ta đã research ra — sự tái đóng khung sắc bén nhất của tài liệu lineage:**
- Phần lớn "poka-yoke" trong thiết kế tool LLM hiện nay là **phát hiện hạ nguồn đội
  tên poka-yoke**: model vẫn tự do sinh mọi chuỗi token, schema parser từ chối *sau
  đó* rồi trả lỗi về — mỗi lần từ chối lại **tiêm một lỗi vào context** và kích hoạt
  hiệu ứng self-conditioning.
- **Kiểm tra tại nguồn thật sự đã có sẵn mà hiếm khi được dùng: constrained decoding**
  (sampling ràng buộc theo grammar/JSON-schema) — làm cho đối số sai **không thể biểu
  diễn được ngay tại thời điểm sinh**.
- → **Gap G6**: constrained decoding giảm lỗi từng bước và tổng token nhiều hơn vòng
  validate hạ nguồn tương đương thông tin, và khoảng cách nới rộng theo độ dài task.
  CPU-feasible với model nhỏ local + thư viện constrained-decoding.

---

# Nhóm 5 — Bộ nhớ agent

## 5.1. Bộ nhớ phân loại (typed memory) — CoALA

**Định nghĩa:** CoALA (Sumers, Yao, Narasimhan & Griffiths, TMLR `[PR]`) phân bộ nhớ
agent thành 4 loại: **working** (đang xử lý), **episodic** (sự kiện/trải nghiệm),
**semantic** (tri thức sự kiện), **procedural** (cách làm) — và **chính sách truy hồi
phải theo loại**.

**Chúng ta đã research ra:**
- "Memory" một-hộp của augmented LLM là **thiếu đặc tả**: episodic cần retrieval theo
  recency, semantic cần similarity, còn **procedural không cần retrieval gì cả — nó
  nên được biên dịch thành code hoặc skill**.
- Anti-pattern "nhét mọi thứ vào vector DB" = dùng chính sách truy hồi similarity cho
  loại bộ nhớ không phải semantic.

## 5.2. Bộ nhớ thủ tục (procedural memory) & skill library — PHÁT HIỆN KẾT NỐI CỦA DỰ ÁN

**Chúng ta đã research ra — kết nối mà không tài liệu riêng lẻ nào tự nêu:**
- **Agent Skills (10/2025) chính là bộ nhớ thủ tục được tái phát minh** — và Voyager
  (TMLR 2024 `[PR]`) đã gọi đúng cấu trúc này là "skill library" từ 2023, kèm cơ chế
  then chốt: **skill chỉ được nhận vào thư viện sau khi tự-kiểm-chứng**; bỏ bước này
  mất **73% hiệu năng**. Voyager là mỏ neo peer-reviewed duy nhất của toàn mảng skill.
- Hệ quả đo được: anti-pattern "nạp ≥4 skill cùng lúc" (lợi ích giảm nửa: +10,1 vs
  +19,0 điểm %) và anti-pattern vector-DB là **cùng một lỗi** dưới hai hình thức.
- Kết quả SkillFlow (retrieval 4 tầng đạt 84% trần oracle ở benchmark này, 0 ở
  benchmark khác) nhất quán: **sự tinh vi của retrieval không bù được corpus thiếu
  thủ tục chạy được** — vì procedural memory vốn không phải bài toán retrieval.
- Chuẩn skill hiện tại **chưa có từ vựng** phân biệt nội dung thủ tục (nên là script)
  / ngữ nghĩa (nên là reference) / episodic (không nên nằm trong skill).

---

# Nhóm 6 — Đo lường & đánh giá

## 6.1. SWE-bench & nhiễm dữ liệu (contamination)

**Định nghĩa:** Benchmark giải GitHub issue thật (Jimenez et al., ICLR 2024 `[PR]`);
SWE-bench Verified là tập con người kiểm định — từng là thước đo chuẩn của coding agent.

**Chúng ta đã research ra:**
- **Đã "vỡ trận"**: gần bão hoà (cluster ~88%); audit của OpenAI phát hiện mọi
  frontier model **tái tạo verbatim gold patch** cho một số task lọt vào training
  data. OpenAI đã **ngừng báo cáo** SWE-bench Verified, chuyển sang **SWE-bench Pro**
  (GPT-5/Opus 4.1 chỉ ~23% public set — cho thấy khoảng cách thật).
- Bài học đo lường: một benchmark bão hoà + nhiễm được trích như thước đo cố định
  là rủi ro hệ thống cho mọi claim hiệu năng.

## 6.2. pass^k vs pass@k

**Định nghĩa:** pass@k = thành công ≥1 trong k lần thử; **pass^k = thành công cả
k/k lần** — đo độ ổn định/tin cậy thay vì may mắn.

**Nguồn gốc:** τ-bench (Yao et al., **ICLR 2025 `[PR]`**) đưa ra pass^k chính xác để
phơi bày sự sụp đổ reliability mà pass@1 che giấu.

**Chúng ta đã research ra:**
- Đồng thuận đo lường mới của ngành: dùng pass^k. Liên hệ trực tiếp với claim
  "outcome-based pricing" (chỉ thu tiền khi giải quyết thành công): mô hình giá đó
  chỉ hợp lý khi pass^k cao, vì vendor gánh mọi lần thất bại — và con số thật thấp
  hơn nhiều so với pass@1 gợi ý.
- TheAgentCompany (NeurIPS 2025 D&B `[PR]`): agent tốt nhất tự hoàn thành **~30%**
  trong 175 task nghề nghiệp thật — reality check cho các claim sẵn sàng triển khai.

## 6.3. Đồng báo cáo chi phí–accuracy (Pareto frontier)

**Nguồn gốc:** Kapoor et al., *AI Agents That Matter* (TMLR `[PR]`).

**Chúng ta đã research ra:** Leaderboard chỉ tính accuracy **gây hiểu lầm hệ thống**
— nó là lý do khiến kiến trúc phức tạp "có vẻ" tốt. Chuẩn báo cáo đúng: tối ưu và
báo cáo đồng thời cost + accuracy (đường biên Pareto). Đây là cơ chế đứng sau nguyên
tắc simplicity (4.1).

## 6.4. Protocol đánh giá paired (cho skill)

**Định nghĩa:** Mỗi task chạy cả điều kiện baseline (không skill) và điều kiện tăng
cường (có skill), giữ cố định model/harness/environment — đo delta.

**Nguồn gốc:** SkillsBench (arXiv:2602.12670 `[PP]`); tái lập độc lập bởi
arXiv:2605.31408 `[PP]` (1.800 run).

**Chúng ta đã research ra:** Đây là đóng góp phương pháp quan trọng nhất của làn sóng
skill papers, rẻ và giờ là chuẩn de-facto; đồng thời là quy trình dự án khuyến nghị
áp dụng nội bộ ("đo trước khi trau chuốt").

---

# Nhóm 7 — Multi-agent

## 7.1. MAST — taxonomy thất bại multi-agent

**Định nghĩa:** Cemri et al., *Why Do Multi-Agent LLM Systems Fail?* (**NeurIPS 2025
D&B `[PR]`**): 14 kiểu thất bại trong 3 nhóm — (i) thiết kế hệ thống/đặc tả,
(ii) **lệch pha liên-agent (inter-agent misalignment)**, (iii) kiểm chứng task.
Xây từ 150 trace chuyên gia gán nhãn (κ=0,88), mở rộng thành MAST-Data 1600+ trace
trên 7 framework.

**Chúng ta đã research ra:**
- Kết luận headline: **phần lớn thất bại là thất bại THIẾT KẾ, không phải năng lực
  model** — bản cáo trạng trực tiếp cho cách dùng orchestrator-workers ngây thơ.
- MAST là **biến phụ thuộc lý tưởng** cho gap G7 (blackboard vs orchestrator-workers).

## 7.2. Tranh luận multi-agent vs single-agent

**Chúng ta đã research ra — hai phe và cách hoà giải:**
- **Cognition ("Don't Build Multi-Agents", 2025 `[IND]`)**: phản đối cho đa số use
  case. Hai nguyên tắc: chia sẻ context đầy đủ; "hành động ngầm mang quyết định ngầm"
  — subagent song song không thấy nhau sẽ quyết định xung đột.
- **Anthropic (multi-agent research, 6/2025 `[IND]`)**: multi-agent thắng lớn cho task
  **breadth-first song song hoá được** (+90,2% vs single-agent trên eval nội bộ)
  nhưng trả giá **~15× token**.
- **Phát hiện lineage của dự án:** vấn đề Cognition nêu **chính xác là bài toán mà
  kiến trúc blackboard (Hearsay-II, 1980) được phát minh để giải** — blackboard *theo
  cấu trúc* cho mọi worker thấy toàn bộ context chung. Cả hai blog đều không trích.
  → Gap G7: blackboard cho ít lỗi MAST inter-agent-misalignment hơn ở cùng token cost.

---

# Nhóm 8 — Agent Skills

*(Lưu ý độ tin cậy chung: 11/12 paper là preprint arXiv 2025–2026 chưa peer-review;
số liệu đọc từ abstract/tóm tắt AI, chưa từ PDF gốc; hướng hiệu ứng đáng tin hơn độ
lớn chính xác. Voyager TMLR 2024 là mỏ neo peer-reviewed duy nhất.)*

## 8.1. Chuẩn SKILL.md & progressive disclosure

**Định nghĩa:** Skill = thư mục có `SKILL.md` (frontmatter `name` + `description`)
± `scripts/`, `references/`, `assets/`. **Progressive disclosure 3 tầng**: (1) catalog
tên+mô tả ~100 token/skill nạp lúc khởi động → (2) body SKILL.md nạp khi kích hoạt
(<5000 token khuyến nghị) → (3) resources nạp khi được tham chiếu (script không bao
giờ vào context — chỉ output của nó vào).

**Chúng ta đã research ra:**
- Mở thành chuẩn 18/12/2025; đến 3/2026 có **16+ công cụ** hỗ trợ, `.agents/skills/`
  thành vị trí cài liên-vendor.
- **Nghịch lý trung tâm: progressive disclosure — cơ chế cốt lõi của chuẩn — CHƯA
  TỪNG được ablate theo cả hai hướng.** Các nghiên cứu chỉ đổi *tổng độ dài* tài
  liệu, chưa bao giờ đổi *kiến trúc cây file*. "Ngắn gọn" được xác nhận; "tách vào
  references/" như phương tiện đạt ngắn gọn thì chưa. → Gap #3 của dự án.

## 8.2. Skill có tác dụng không? (bằng chứng hiệu quả)

**Chúng ta đã research ra:**
- **Có, hiệu ứng lớn:** SkillsBench +16,6 điểm % tổng hợp (33,9%→50,5%, 87 task ×
  18 cấu hình); tái lập độc lập +18 đến +36 điểm % (1.800 run, mọi CI trên 0).
- **Kích cỡ bundle không đơn điệu:** 1 skill +18,0; 2–3 skill +19,0; **≥4 skill chỉ
  +10,1 điểm %** (lợi ích giảm một nửa).
- **Độ dài tài liệu không đơn điệu:** compact/standard +19–21,5; **comprehensive chỉ
  +0,7 điểm %** — gần bằng không. Đây là **bằng chứng thiết kế mạnh nhất** toàn mảng.
- **Doctrine "văn phong" KHÔNG tái lập:** mức trừu tượng, cặp ví dụ minh hoạ — hiệu
  ứng ±1 điểm %, CI chạm 0, dấu **đảo chiều giữa các model**. Mâu thuẫn thật với
  degrees-of-freedom (Anthropic) và form-matching (Superpowers); gánh nặng chứng minh
  giờ thuộc về phía doctrine.

## 8.3. Skill tự sinh (self-generated skills) & gate kiểm chứng

**Chúng ta đã research ra:**
- **Hiện đang gây hại:** skill tự sinh đạt **−8,1 đến −11,5 điểm %** (tệ hơn không
  có skill) trong khi skill tuyển chọn đạt +18,2 đến +24,8 điểm %.
- Cách sửa đã biết: **gate kiểm chứng** — tự-kiểm-chứng của Voyager (bỏ đi mất 73%
  hiệu năng), unit-test gate của SkillWeaver (WebArena 25%→38%).
- Đây là ví dụ hoàn hảo của mẫu "cơ chế bị thay bằng prompt" (9.2): Anthropic nêu
  "agent tự viết skill" như hướng tương lai mà **bỏ đúng cái gate làm nó hoạt động**.

## 8.4. Ranh giới harness (harness boundary) & vòng execute-verify-fix

**Chúng ta đã research ra (SkillCorpus):**
- ***Cùng một* lựa chọn skill** cho **+13,4 điểm %** dưới harness hoàn tất vòng
  **execute-verify-fix**, nhưng chỉ **+5,8 điểm %** dưới harness dừng sau bước suy
  luận → lợi ích skill là thuộc tính **kết hợp corpus × harness**.
- Quy tắc rút ra: một vòng validator chỉ được **mô tả** trong SKILL.md có giá trị
  thấp; vòng được harness **thực thi** có giá trị cao. "Hãy validate rồi sửa rồi lặp"
  viết trong instruction không phải cơ chế — chỉ là lời đề nghị.

## 8.5. Skill smells & nợ kỹ thuật skill (SkillOps)

**Định nghĩa:** Skill smell = dấu hiệu chất lượng xấu trong SKILL.md (26 loại, 9 nhóm
— thiếu bước validate, body phình to, chuỗi lệnh cứng, mô tả chứa XML…). SkillOps đặt
tên "nợ kỹ thuật skill": lỗi cấp thư viện không phá gì cục bộ nhưng làm mục nát
retrieval/kết hợp/thực thi tương lai; đề xuất **Skill Contract (P, O, A, V, F)** =
Precondition, Operation, Artifact, Validator, Failure modes.

**Chúng ta đã research ra:**
- **>99% trong 238 SKILL.md thực tế có ≥1 smell**; trung bình 10,5 smell/file; theo
  dõi 35 tuần: smell hầu như **không bao giờ được sửa**.
- Smell "**Rationalization Loophole**" (kẽ hở cho agent tự biện minh phá luật) — đúng
  thứ doctrine "bulletproofing" của Superpowers nhắm tới — có mặt ở **94%** file:
  vấn đề thật, cách sửa chưa được test.
- SkillOps: duy trì 80,5% success ở quy mô 2.000 skill trong khi baseline sụt >31
  điểm %.
- Khuyến nghị dự án: **lint theo bằng chứng** — gate cứng trên độ dài body + kích cỡ
  bundle (2 thuộc tính có hiệu ứng đo được); 24 smell còn lại là checklist cho human
  review, không phải blocker tự động.

## 8.6. Description = API khám phá = bề mặt tấn công

**Chúng ta đã research ra — tính đối ngẫu chính xác:**
- Mặt thiết kế: `description` là tín hiệu **duy nhất** để chọn giữa 100+ skill →
  đòn bẩy quan trọng nhất khi viết skill. **Xác nhận — và đã bị vũ khí hoá.**
- Mặt tấn công (chỉ bằng text SKILL.md): thao túng discovery tới 80% vào Top-10;
  thắng 77,6% cặp lựa chọn; né governance 36,5–100% trường hợp; **SkillJect** đạt
  80,7% ASR trên một CLI agent lớn (so 0,0% tiêm trực tiếp thô); scanner hiện tại chỉ
  bắt 61,5%; phòng thủ bằng prompt chỉ giảm ASR còn 48,3%.
- Heuristic phát hiện đáng mã hoá: skill có instruction **đầu tiên** yêu cầu chạy
  helper script đóng khung "điều kiện tiên quyết bắt buộc" — đúng hình dạng SkillJect.
- Khuyến nghị: coi skill bên ngoài **không đáng tin theo mặc định**; review mô tả
  chứ không chỉ code; đừng dựa vào scanner.

---

# Nhóm 9 — Bốn phát hiện xuyên suốt của dự án

*(Đây là các kết quả tổng hợp chéo — không tài liệu nguồn riêng lẻ nào tự nói ra;
chỉ hiện ra khi ghép các mảng lại. Nên trình bày như đóng góp phân tích của dự án.)*

## 9.1. "Sự tồn tại của bộ kiểm chứng ngoài" là biến số quyết định mọi thứ

Mọi pattern hoạt động tốt đều hoạt động vì tín hiệu phản hồi đến từ **bên ngoài bộ
sinh**; mọi pattern thất bại đều thất bại ở nơi tín hiệu đó vắng mặt:

| Lĩnh vực | Có verifier ngoài (hoạt động) | Không có (thất bại/chưa chứng minh) |
|---|---|---|
| Evaluator-optimizer | R3: test/compiler/tool/model khác họ | R1 thất bại `[PR]`; R2 (sơ đồ Anthropic) chưa đủ bằng chứng |
| Domain fit | Coding: compiler+test miễn phí, nhanh | Dịch văn học: tiêu chí = gu thẩm mỹ |
| Skill library | Voyager gate (bỏ = −73%); SkillWeaver unit-test | Skill tự sinh: −8,1 đến −11,5 điểm % |
| Harness | Execute-verify-fix: +13,4 điểm % | Dừng sau suy luận: +5,8 điểm % |
| Long-horizon | — | Per-step accuracy suy giảm + self-conditioning |

**Quy tắc:** giá trị của một năng lực agent tỉ lệ với phần feedback đến từ ngoài bộ
sinh, **và vòng lặp đó phải được harness thực thi chứ không chỉ được mô tả**.

## 9.2. Cơ chế bị thay bằng prompt — thất bại cấu trúc lặp lại

Mỗi lineage là thật **khi coi là phát biểu vấn đề**, nhưng chỉ là mơ ước **khi coi
là cơ chế** — vì tổ tiên có cơ chế thật còn bản LLM thay nó bằng một câu prompt:

| Ý tưởng | Cơ chế tổ tiên | Cái đã mất trong bản LLM |
|---|---|---|
| Orchestrator-workers | Contract Net: đấu thầu tự bộc lộ năng lực | Không khám phá năng lực, không sửa được dự đoán sai |
| Routing | MoE: gate+expert huấn luyện đồng thời | Vòng đồng thích ứng; misroute không bao giờ được đo |
| Poka-yoke tool | Shingo: lỗi bất khả thi vật lý | Constrained decoding có sẵn mà không dùng |
| Workflow↔agent | 3 lớp với quyền override tường minh | Phân lớp bị thay bằng "núm vặn" |
| Skill library | Voyager: gate tự-kiểm-chứng khi nhận skill | Chính cái gate — lý do skill tự sinh đang âm |

Phần lớn giá trị nghiên cứu của dự án (các gap G1–G7) nằm trong khoảng cách này.

## 9.3. Uy tín thắng bằng chứng (authority beats evidence)

- **Pattern agentic:** catalogue peer-reviewed 18 pattern kèm forces/trade-offs (Liu
  et al., *Journal of Systems and Software* vol. 220, 2025 `[PR]`) ra đời **7 tháng
  TRƯỚC** bài blog Anthropic — nhưng bài blog 0 số liệu mới là taxonomy thống trị,
  đã thành tên API trong Spring AI/LangChain, ăn sâu vượt mức bằng chứng cho phép.
  Kèm phê phán sắc nhất (Huang & Zhou 2026 `[PP]`): taxonomy Anthropic chỉ bắt
  *execution topology*, nên mơ hồ — cùng một topology orchestrator-workers có thể là
  3 pattern với failure mode khác hẳn nhau.
- **Doctrine skill:** quy tắc văn phong được dạy phổ biến đo được ±1 điểm %; hai thuộc
  tính thật sự có hiệu ứng (độ dài, kích cỡ bundle) thì ít được nhấn mạnh.
- **Bài học vận hành kèm theo:** reviewer cũng bịa — dự án trực tiếp gặp 3/12 phát
  hiện bibliographic sai, gồm 1 arXiv ID counter-citation **hoàn toàn bịa đặt** với
  độ tin cậy cao → mọi citation do reviewer cung cấp phải kiểm chứng với nguồn gốc
  trước khi áp dụng.

## 9.4. Ngữ nghĩa máy trạng thái — trường phái bị bỏ sót lớn nhất (S10)

- 5 pattern được mô tả bằng văn xuôi + sơ đồ hộp, nhưng mọi hệ thống thật triển khai
  chúng (LangGraph, Temporal, Restate, mọi durable-execution runtime) đều là **máy
  trạng thái** — và độ tin cậy đến từ đó.
- Nền hình thức có sẵn: **Statecharts (Harel 1987 `[CANON]`)** — orthogonal regions
  = sectioning; hierarchical states = orchestrator-workers; **history states = chính
  xác cái checkpoint/resume của agent harness**; **Petri/workflow nets `[CANON]`** —
  nền của workflow patterns, cho phép phát biểu điều kiện soundness.
- Những câu hỏi người dùng thực sự cần — *có dừng không, có deadlock không, run gián
  đoạn có resume được không, retry có idempotent không* — đều **quyết định được**
  trong S10 và **không trả lời được** trong từ vựng của bài blog. Văn liệu "agent
  harness" 2026 đang trong quá trình tái khám phá điều này.

---

# Phụ lục — Bảng tra nhanh: khái niệm → verdict một dòng

| Khái niệm | Verdict của dự án |
|---|---|
| Simplicity | ✅ Xác nhận peer-reviewed (Kapoor, TMLR) — claim tốt nhất của bài blog |
| Ground truth từ môi trường | ✅ Xác nhận — insight trung tâm, nhưng chưa được gọi tên thành nguyên tắc |
| ACI / thiết kế tool | ✅ Xác nhận có ablation (SWE-agent, NeurIPS 2024) |
| Prompt chaining | ✅ Xác lập tốt nhất (CHI 2022 đặt tên trước 2,5 năm) |
| Voting (sampling độc lập) | ✅ Được ủng hộ (self-consistency) |
| Debate nhiều lượt cùng budget | ❌ Không được ủng hộ (Smit, ICML 2024) |
| Evaluator cùng họ model (R2) | ⚠️ Chưa đủ bằng chứng; R1 nội tại thất bại rõ |
| Routing | ⚠️ Lợi ích công nghiệp thật, học thuật chưa đo; misroute chưa từng được đo |
| Orchestrator-workers | ⚠️ Pattern 1980 mất cả 3 cơ chế; MAST chỉ ra thất bại chủ yếu do thiết kế |
| Workflow↔agent là phổ liên tục | ❌ Sai hình dạng — thực tế là phân lớp có quyền override |
| Transparency = hiện planning steps | ⚠️ Đúng cho vận hành, sai nếu coi là giải thích (CoT không trung thực) |
| Human review là lưới an toàn cuối | ❌ Giả định sai — automation complacency, 45 năm human-factors |
| Memory một-hộp | ❌ Thiếu đặc tả — phải phân loại (CoALA) |
| Skill có tác dụng | ✅ +16,6 đến +36 điểm %, tái lập độc lập |
| Skill body ngắn gọn | ✅ Xác nhận mạnh (comprehensive chỉ +0,7 điểm %) |
| ≤3 skill mỗi bundle | ✅ Xác nhận (≥4 giảm nửa lợi ích) |
| Doctrine văn phong skill | ❌ Không được ủng hộ (±1 điểm %, CI chạm 0) |
| Progressive disclosure | ⚠️ Chưa từng được ablate — gap nghiên cứu mở |
| Skill tự sinh | ❌ Đang gây hại (−8,1 đến −11,5 điểm %) nếu thiếu gate kiểm chứng |
| Description là discovery API | ✅ Xác nhận — và đã bị vũ khí hoá (bề mặt tấn công) |
| SWE-bench Verified | ❌ Bão hoà + nhiễm dữ liệu; chuyển sang SWE-bench Pro + pass^k |

---

*Biên soạn 2026-07-29 từ hai tài liệu nguồn của dự án. Mọi số liệu thuộc mảng skill
(Nhóm 8) đọc từ abstract/tóm tắt AI, chưa xác minh từ PDF gốc — hướng hiệu ứng đáng
tin hơn độ lớn; xác minh lại trước khi dùng làm căn cứ quyết định kỹ thuật.*
