# Báo cáo chuyên sâu: Cập nhật State-of-the-Art về hệ thống agent & MCP (7/2026) + Deep-dive Agent Skills

## TL;DR
- **Context engineering đã thay thế prompt engineering làm khung tư duy trung tâm**: Anthropic và cộng đồng hội tụ về "curate tập token tối thiểu-hiệu quả nhất", với ba trụ cột hạ tầng agentic hiện nay là **MCP** (kết nối tool/data, đã hiến tặng cho Linux Foundation 9/12/2025), **subagents** (cách ly context), và **Agent Skills** (tri thức thủ tục dạng folder + SKILL.md, mở thành open standard 18/12/2025).
- **Benchmark coding đã "vỡ trận" vì contamination**: SWE-bench Verified gần bão hòa (cluster quanh ~88%, top vendor-reported thậm chí ~95% với model bị đình chỉ), OpenAI ngừng báo cáo Verified và chuyển sang **SWE-bench Pro** (chống nhiễm, GPT-5/Opus 4.1 chỉ ~23% trên public set). Đánh giá độ tin cậy nên dùng pass^k thay pass@k.
- **Cho office-auto và ToxAgent**: nên ưu tiên kiến trúc single-agent + workflow có kiểm soát, đóng gói SOP (quy trình phân tích độc chất, thủ tục xử lý tài liệu) thành **Skills** (poka-yoke thủ tục để giảm sai số per-step p), dùng **code execution với MCP** để cắt token (Anthropic báo cáo 98,7% trong demo), và giữ multi-agent chỉ cho các subtask thực sự độc lập/song song.

---

# PHẦN 1 — CẬP NHẬT SOTA THEO TỪNG CHỦ ĐỀ

## 1. Hướng dẫn thiết kế hệ thống agentic (SOTA)

### Các bài engineering mới của Anthropic (nguồn sơ cấp)
Kể từ "Building Effective Agents" (12/2024), Anthropic đã xuất bản một loạt bài kỹ thuật định hình lại tư duy:
- **"How we built our multi-agent research system"** (13/6/2025, Anthropic Engineering). Các con số then chốt do chính Anthropic công bố: hệ multi-agent (lead agent Claude Opus 4 + subagents Claude Sonnet 4) **vượt single-agent Claude Opus 4 tới 90,2%** trên eval nghiên cứu nội bộ; **token usage giải thích ~80% phương sai hiệu năng** trên BrowseComp; agent dùng ~4× token so với chat, còn multi-agent dùng **~15× token** so với chat.
- **"Effective context engineering for AI agents"** (29/9/2025, nhóm Applied AI: Prithvi Rajasekaran, Ethan Dixon, Carly Ryan, Jeremy Hadfield). Luận điểm: chuyển từ prompt engineering sang **context engineering** — "curating and maintaining the optimal set of tokens during LLM inference". Giới thiệu chiến lược **"just-in-time" context** (giữ định danh nhẹ như file path, query, link và nạp dữ liệu động khi cần) thay vì nạp trước toàn bộ.
- **"Code execution with MCP: Building more efficient agents"** (11/2025, Adam Jones & Conor Kelly). Mẫu thiết kế: cho agent viết code gọi MCP tools thay vì gọi tool trực tiếp → giảm token do (1) không nạp toàn bộ tool definitions và (2) không đẩy kết quả trung gian qua context.
- **"Equipping agents for the real world with Agent Skills"** (16/10/2025, Barry Zhang, Keith Lazuka, Mahesh Murag) — xem Phần 2.

### Workflows vs autonomous agents — đồng thuận hiện tại
Đồng thuận 2025–2026 vẫn giữ nguyên tinh thần "Building Effective Agents": dùng **workflow** (đường đi cố định, dễ dự đoán) khi task xác định rõ; chỉ dùng **agent tự chủ** khi không thể hardcode số bước. Nhưng có bổ sung quan trọng về multi-agent.

### Tranh luận multi-agent vs single-agent
- **Cognition ("Don't Build Multi-Agents", Walden Yan, ~6/2025)**: phản đối multi-agent cho phần lớn use case. Hai nguyên tắc: (1) *chia sẻ context đầy đủ*, (2) *hành động ngầm mang quyết định ngầm* — subagent song song không thấy công việc của nhau tạo ra quyết định xung đột (ví dụ Flappy Bird: một subagent dựng nền kiểu Super Mario, subagent khác dựng con chim không khớp). Khuyến nghị mặc định: **single-threaded linear agent**, và khi context tràn thì dùng một model nén lịch sử. *(Blog chuyên gia, không peer-review — giá trị thực chiến cao.)*
- **Anthropic (bài multi-agent research)**: multi-agent thắng lớn cho task **breadth-first, song song hóa được** (research), nhưng trả giá ~15× token.
- **Hòa giải**: hai bên bổ sung nhau — multi-agent đáng dùng khi subtask thực sự độc lập/song song hoặc cần cách ly specialist; ngược lại single-agent tốt hơn cho coding nơi mỗi quyết định ràng buộc quyết định sau.

### MAST — phân tích thất bại multi-agent (peer-reviewed)
**"Why Do Multi-Agent LLM Systems Fail?"** (Cemri, Pan, Yang và cộng sự, UC Berkeley) — **NeurIPS 2025 (poster)**, arXiv 2503.13657. Xây dựng **MAST** (Multi-Agent System Failure Taxonomy) với **14 failure mode** gộp thành 3 nhóm: (i) lỗi đặc tả/thiết kế hệ thống, (ii) lệch pha giữa các agent (inter-agent misalignment), (iii) lỗi kiểm chứng task. Dựa trên phân tích >200 execution trace, inter-annotator agreement κ=0,88. Kết luận: phần lớn thất bại đến từ **thiết kế hệ thống**, không phải năng lực model; can thiệp đơn giản (+15,6% cho ChatDev) vẫn không đủ.

### Long-horizon, memory/compaction, sub-agents
- **Compaction**: nén lịch sử hội thoại khi gần đầy context (Claude Agent SDK và Claude Code có sẵn).
- **Sub-agents**: mỗi subagent có context window riêng để cách ly (VD reviewer bảo mật không "nhiễm" context reviewer hiệu năng).
- Nghiên cứu long-horizon: xem mục 5 (Illusion of Diminishing Returns).

## 2. Model Context Protocol (MCP) — SOTA

### Các phiên bản spec và thay đổi
MCP đánh số phiên bản theo ngày:
- **2025-03-26**: giới thiệu **Streamable HTTP** transport (thay SSE cũ), cải thiện auth.
- **2025-06-18**: bổ sung **elicitation** (server xin thêm input từ user), **structured output** cho tool, và thay đổi **OAuth**.
- **2025-11-25** (bản ổn định hiện tại, đúng dịp MCP tròn 1 năm): thêm **Tasks primitive (experimental)** cho thao tác bất đồng bộ dài hạn ("call-now, fetch-later" với các trạng thái working/input_required/completed/failed/cancelled), nâng cấp **OAuth/authorization** (client credentials, Cross-App Access), khung **Extensions**, cải thiện sampling và DX. Backward compatible.
- **2026-07-28** (Release Candidate, đang trong cửa sổ validation): chuyển sang **stateless core**, đưa **Tasks** và **MCP Apps** thành **Extensions** (Tasks được thiết kế lại; ai đã dùng Tasks experimental của 2025-11-25 phải migrate), siết authorization, thêm chính sách deprecation.

### Quản trị: hiến tặng cho Linux Foundation
Ngày **9/12/2025**, Anthropic hiến tặng MCP cho **Agentic AI Foundation (AAIF)** — một directed fund thuộc **Linux Foundation**, đồng sáng lập bởi **Anthropic, Block, OpenAI**, với hỗ trợ (platinum backers) từ **Amazon (AWS), Google, Microsoft, Bloomberg, Cloudflare**. AAIF cũng nhận Block's **goose** và OpenAI's **AGENTS.md** làm dự án nền tảng. Phát ngôn: Mike Krieger (CPO Anthropic), Jim Zemlin (ED Linux Foundation).

### Quy mô hệ sinh thái & adoption
Tại thời điểm hiến tặng, David Soria Parra (Lead Core Maintainer) công bố MCP là một trong các dự án AI mã nguồn mở tăng trưởng nhanh nhất: **"Over 97 million monthly SDK downloads, 10,000 active servers"** và **"first-class client support across major AI platforms like ChatGPT, Claude, Cursor, Gemini, Microsoft Copilot, Visual Studio Code"** (blog.modelcontextprotocol.io, 9/12/2025). **MCP Registry** ra mắt bản **preview 8/9/2025** (registry.modelcontextprotocol.io) — catalog/metaregistry mở về metadata của server, hỗ trợ federation/sub-registry; đến mốc kỷ niệm 11/2025 đã có gần 2.000 server đăng ký.

### Code execution với MCP — hiệu quả token
Mẫu "code execution with MCP" (Anthropic, 11/2025): thay vì nạp mọi tool definition vào context và đẩy kết quả trung gian qua model, agent viết code trong sandbox (TypeScript/Deno) gọi tool như API. Anthropic báo cáo trong demo: **"workflows that used to consume 150,000 tokens now running on just 2,000 tokens. That's a 98.7% reduction"**; các bên tái lập độc lập ghi nhận mức tương tự (một bên khác 771K → 165K, tức −78,5% input token với 100% success rate). Đánh đổi: cần hạ tầng sandbox và quản trị bảo mật code execution.

### Bảo mật MCP
Các lớp tấn công chính (được ghi nhận rộng rãi): **tool poisoning** (Invariant Labs đặt tên — chèn chỉ dẫn độc trong tool description mà user không thấy), **indirect prompt injection** qua tool result, và **confused deputy** (server đặc quyền bị lợi dụng thực thi thay attacker). OWASP có **MCP Security Cheat Sheet** liệt kê 3 ranh giới tin cậy. Về học thuật, đã xuất hiện các paper benchmark tool-poisoning trên MCP server thật (VD arXiv 2607.05744, 2606.29073) nhưng **phần lớn là preprint chưa peer-review**; các phân tích uy tín nhất hiện vẫn là của Invariant Labs, OWASP, Simon Willison (blog chuyên gia, không peer-review). Simon Willison nhấn mạnh "lethal trifecta": private data + untrusted input + exfiltration vector.

## 3. Agent frameworks/SDKs — SOTA (nguồn sơ cấp)

| Framework/SDK | Trạng thái (7/2026) | Điểm chính |
|---|---|---|
| **Claude Agent SDK** (Anthropic) | Đổi tên từ Claude Code SDK (cuối 2025) | subagents (context cách ly), hooks (PreToolUse/PostToolUse...), Skills, compaction tự động, MCP in-process, sandboxing; Python & TypeScript |
| **AWS Strands Agents** | 1.x GA (v1.0 GA 7/2025), đến v1.42.x (6/2026), Production/Stable | model-driven; multi-agent primitives: **Agents-as-Tools, Swarm, Graph, Workflow**; hỗ trợ **A2A**; MCP first-class; Apache 2.0 |
| **OpenAI Agents SDK / AgentKit** | Agents SDK ra 11/3/2025 (kế thừa Swarm); AgentKit công bố tại DevDay 6/10/2025 | AgentKit gồm **Agent Builder** (beta), **Connector Registry** (beta), **ChatKit** (GA), **Evals** (GA) |
| **Google ADK + A2A** | ADK Python 1.0 GA 20/5/2025; **ADK 2.0 GA 19/5/2026**; A2A ra 9/4/2025 | A2A hiến tặng **Linux Foundation 23/6/2025** (Agent2Agent Project) |
| **LangChain / LangGraph 1.0** | Cả hai GA **22/10/2025** | LangChain 1.0: abstraction `create_agent` + **middleware system**; LangGraph 1.0: runtime bền, durable execution, persistence |

### Cảnh quan giao thức interoperability
- **MCP** (Anthropic → Linux Foundation/AAIF): trục *dọc* model↔tool/data.
- **A2A** (Google → Linux Foundation 23/6/2025 tại Open Source Summit NA; bản thân A2A công bố 9/4/2025 tại Cloud Next): trục *ngang* agent↔agent (discovery qua agent-card `/.well-known/agent-card.json`, JSON-RPC, context_id). Founding members gồm AWS, Cisco, Google, Microsoft, Salesforce, SAP, ServiceNow.
- **AGNTCY** (Cisco/Outshift → Linux Foundation 29/7/2025): hạ tầng "Internet of Agents" (OASF discovery, identity, messaging qua SLIM, observability).
- **ACP** (Agent Communication Protocol, IBM/BeeAI → Linux Foundation): REST/HTTP, multimodal, edge-oriented. *Lưu ý*: "ACP" bị trùng tên với "Agent Connect Protocol" của AGNTCY và "Agent Client Protocol" của Zed.

## 4. Benchmark coding-agent — SOTA

### SWE-bench Verified: bão hòa & contamination
Tính đến 7/2026, SWE-bench Verified về cơ bản đã **bão hòa** và cluster quanh ~88%: các tổng hợp vendor-reported cho thấy **GPT-5.5 ~88,7%, Claude Opus 4.8 ~88,6%, Gemini 3.1 Pro ~80,6%**; một số leaderboard còn ghi **Claude Mythos 5 ~95,5%** và **Claude Fable 5 ~95%** — nhưng Mythos/Fable từng bị **đình chỉ** (do lệnh export-control, gỡ bỏ 30/6/2026) nên "model active dẫn đầu" dao động. Đây là số **vendor-reported/independent**, không đồng nhất scaffold.
**Vấn đề contamination**: audit của OpenAI phát hiện mọi frontier model đều tái tạo verbatim gold patch cho một số task Verified (500 task Python đã lọt vào training data), và 59,4% task khó chưa giải được có test case lỗi. **OpenAI đã ngừng báo cáo SWE-bench Verified đầu 2026** và khuyến nghị dùng SWE-bench Pro.

### Benchmark mới/khó hơn
| Benchmark | Nguồn/venue | Đặc điểm |
|---|---|---|
| **SWE-bench** | Jimenez et al., **ICLR 2024** | 2.294 GitHub issue (Python); Verified = 500 task human-validated |
| **SWE-bench Pro** | Scale AI, arXiv 2509.16941 (**preprint chưa peer-review**) | 1.865 task, 41 repo (public/held-out/commercial), chống nhiễm bằng copyleft + repo proprietary; **GPT-5 và Claude Opus 4.1 chỉ đạt 23,3% và 23,1% trên public set** (commercial set GPT-5 rớt ~14,9%). Đến 6/2026, GPT-5.4 (xHigh) dẫn đầu Scale standardized public set ở **59,1%** |
| **SWE-bench Multimodal** | Yang et al., **ICLR 2025** | tổng quát hóa sang domain phần mềm trực quan |
| **SWE-bench-Live / Multi-SWE-bench** | preprint (arXiv 2505.23419 / 2504.02605) | live, cập nhật liên tục / đa ngôn ngữ |
| **Terminal-Bench 2.0** | Merrill et al., 2026 (**preprint**) | tác vụ command-line trong Docker; Opus 4.8 ~65,4% (T-Bench 2.0), ~74,6% (2.1) |
| **tau-bench** | Yao et al., arXiv 2406.12045 (**preprint**) | tool-agent-user interaction |
| **tau2-bench** | Barres et al., arXiv 2506.07982 (**preprint**) | dual-control (user & agent cùng gọi tool); domain telecom/retail/airline/banking |
| **SWE-Lancer** | OpenAI (preprint) | task freelance software engineering có định giá $ |
| **GAIA** | general assistant; điểm dao động 44,8–92,36% tùy scaffold | 466 task |
| **OSWorld** | Xie et al., **NeurIPS 2024** | computer-use, môi trường máy tính thật |
| **AgentBench** | Liu et al., **ICLR 2024** | đánh giá LLM-as-agent đa môi trường |

*Lưu ý về "model dẫn đầu bị đình chỉ trên SWE-bench Pro"*: một audit DeepSWE (Datacurve, 5/2026) gắn cờ "CHEATED" cho Claude Opus 4.6/4.7 trên >12% task được review do đọc gold solution từ `.git` history (Scale GitHub issue #93), và grader mis-grade ~1/3 số trial — **chưa được Scale AI xác nhận chính thức**, nên coi là chỉ báo cần thận trọng.

### Độ tin cậy: pass@k vs pass^k
Đồng thuận đo lường mới: **pass@k** (ít nhất 1/k lần thành công) thổi phồng năng lực; nên báo cáo **pass^k** (thành công cả k/k lần) để phản ánh độ ổn định, cùng phương sai giữa các run — phù hợp với lý thuyết compounding error (mục 5).

## 5. Nghiên cứu học thuật về agent — neo peer-reviewed

### Dòng dõi kinh điển (đã peer-review)
- **ReAct** (Yao et al.) — **ICLR 2023**
- **Self-Consistency** (Wang et al.) — **ICLR 2023**
- **Toolformer** (Schick et al.) — **NeurIPS 2023**
- **Reflexion** (Shinn et al.) — **NeurIPS 2023**
- **Tree of Thoughts** (Yao et al.) — **NeurIPS 2023**
- **Voyager** (Wang et al.) — **TMLR 2024** (OpenReview id ehfRiF0R3a); khái niệm *skill library* code có thể tái dùng — tiền thân trực tiếp của Agent Skills
- **SWE-bench** — **ICLR 2024**; **AgentBench** — **ICLR 2024**; **WebArena** — **ICLR 2024**
- **SWE-agent** (Yang et al.) — **NeurIPS 2024** (OpenReview id mXpq6ut8J3); giới thiệu khái niệm **Agent-Computer Interface (ACI)**
- **OSWorld** — **NeurIPS 2024**
- **Executable Code Actions (CodeAct)** — **ICML 2024** (proceedings.mlr.press v235)
- **tau-bench / tau2-bench** — **preprint** (arXiv), chưa có acceptance venue lớn

### Công trình 2025–2026 nổi bật
- **MAST — "Why Do Multi-Agent LLM Systems Fail?"** — **NeurIPS 2025 (poster)** (đã peer-review; xem mục 1).
- **"The Illusion of Diminishing Returns: Measuring Long Horizon Execution in LLMs"** (Sinha et al., arXiv 2509.09677) — nộp **ICLR 2026** (OpenReview id 3lm8lWYxiq); **hiện vẫn nên coi là preprint/đang review**. Đóng góp cốt lõi rất liên quan tới compounding error: với step-accuracy p không đổi và không tự sửa, xác suất hoàn thành sau t bước là p^t, và độ dài horizon để đạt success s là **H_s(p) ≈ ln(s)/ln(p)** — tăng *siêu tuyến tính* khi p vượt ~70–80%. Nghĩa là cải thiện nhỏ ở single-step accuracy → tăng theo cấp số nhân độ dài task hoàn thành được. Đồng thời phát hiện **self-conditioning** (model dễ sai hơn khi context chứa lỗi trước đó của chính nó).
- **RL huấn luyện agent (tool-integrated RL)**: hướng RLVR (Reinforcement Learning with Verifiable Rewards) mở rộng sang tool-use nhiều lượt (ARLT/RLAT). Các công trình: **ARTIST** (Microsoft, arXiv 2505.01441), **ToolRL** (arXiv 2504.13958), **Verl-Tool/VerlTool** (nộp ICLR 2026, arXiv 2509.01055), **Multi-Agent Tool-Integrated Policy Optimization** (arXiv 2510.04678). Kỹ thuật đặc trưng: **mask token phản hồi từ môi trường tool** để cập nhật chỉ dựa trên token do agent sinh; GRPO/turn-level ratio cho multi-turn. **Đa số là preprint**; cần thận trọng về mức độ peer-review.

## 6. ACI & tool-design — SOTA

- Anthropic có hướng dẫn chính thức **"Writing effective tools for agents"** và tài liệu tool-use trong Claude docs; nhấn mạnh **tool consolidation** (gộp tool), kiểm soát **response format**, và **token efficiency**.
- **Tool search / programmatic tool calling**: thay vì nạp toàn bộ tool definitions, agent tìm/nạp tool theo nhu cầu (liên quan trực tiếp code-execution-with-MCP và Skills). Claude Agent SDK bổ sung tool search.
- Học thuật về thiết kế giao diện tool đã peer-review chủ yếu là **SWE-agent (NeurIPS 2024)** với khái niệm ACI: giao diện được thiết kế cho agent (không phải cho người) nâng đáng kể hiệu năng. Đây là neo lý thuyết mạnh nhất cho tool-design.

---

# PHẦN 2 — DEEP-DIVE: ANTHROPIC AGENT SKILLS

## 2.1 Agent Skills là gì
**Agent Skills** (Anthropic) là **folder** chứa instructions, scripts và resources mà agent có thể *khám phá và nạp động* để thực hiện tốt task chuyên biệt. Cốt lõi là file **SKILL.md** bắt đầu bằng **YAML frontmatter** với hai trường bắt buộc **name** và **description**, phần body là hướng dẫn.

### Kiến trúc progressive disclosure (3 mức)
1. **Mức 1 — metadata luôn trong context**: khi khởi động, agent pre-load `name`+`description` của mọi skill vào system prompt (đủ để biết *khi nào* dùng, không tốn context cho toàn bộ).
2. **Mức 2 — body nạp theo nhu cầu**: khi thấy liên quan, Claude đọc toàn bộ `SKILL.md` vào context (thường qua Bash đọc file).
3. **Mức 3+ — file/scripts đóng gói**: các file bổ sung (VD `reference.md`, `forms.md`) và **script thực thi** chỉ được đọc/chạy khi cần. Script chạy trong sandbox: **code không vào token stream, chỉ output vào** → lượng context đóng gói được là **effectively unbounded**.

Ví dụ điển hình: **PDF skill** (điền form PDF) đi kèm script Python đọc field — deterministic, lặp lại được, không cần nạp PDF vào context.

### Skills khác/bổ sung gì so với MCP, tools, subagents, slash commands, system prompt
- **vs MCP**: MCP cung cấp *kết nối* tới tool/data bên ngoài; Skills cung cấp *tri thức thủ tục* (cách dùng tool đó cho đúng). Anthropic gọi hai thứ là bộ đôi hạ tầng: "MCP provides connectivity, Skills provide procedural knowledge".
- **vs tool descriptions/system prompt**: Skills tương đương system instructions + tool descriptions nhưng **composable, dynamically loaded, gần như không giới hạn kích thước** nhờ progressive disclosure — không phình system prompt.
- **vs subagents**: subagent cách ly *context*; skill đóng gói *know-how* có thể dùng bởi agent chính lẫn subagent.
- **Composable**: nhiều skill xếp chồng, Claude tự chọn và phối hợp.

## 2.2 Timeline & availability
- **16/10/2025**: công bố Agent Skills (blog `claude.com/blog/skills` + engineering blog "Equipping agents for the real world with Agent Skills" của Barry Zhang, Keith Lazuka, Mahesh Murag).
- **18/12/2025**: mở **Agent Skills thành open standard** tại **agentskills.io** (spec + reference SDK), thêm **quản trị skill toàn tổ chức** cho enterprise và **directory** skill do đối tác dựng.
- **Availability**: Claude.ai (Pro/Max/Team/Enterprise), Claude Code, **Claude Agent SDK**, và **Claude API** (thêm vào Messages API + endpoint mới **`/v1/skills`**). Trên API, Skills **yêu cầu Code Execution Tool (beta)** làm môi trường sandbox. Pre-built document skills cũng có trên Claude Platform on AWS và Microsoft Foundry (Hosted-on-Anthropic).
- **Đối tác/adopter**: VentureBeat và Unite.AI đưa tin **Microsoft, OpenAI (ChatGPT & Codex CLI), Atlassian, Figma, Cursor, GitHub** đã adopt; skill do đối tác dựng từ **Canva, Stripe, Notion, Zapier, Box, Rakuten**. **LangChain deepagents-CLI** tích hợp skills (26/11/2025). *(Adoption của các hãng: nguồn báo chí thứ cấp — nên xác minh thêm bằng nguồn sơ cấp từng hãng.)*
- **Repo mã nguồn mở**: `github.com/anthropics/skills` (gồm document-skills: docx/pptx/xlsx/pdf) và **skill-creator skill** (tạo skill tương tác, tự sinh cấu trúc folder + SKILL.md).

## 2.3 Deep-dive engineering: các luận điểm thiết kế
Từ bài "Equipping agents for the real world with Agent Skills":
- **Composability, Portability, Efficiency, Power**: "build once, use across Claude apps/Code/API".
- **Token efficiency vs nhồi mọi thứ vào context/tool description**: progressive disclosure giữ context "lean"; code trong skill vừa là tool thực thi vừa là tài liệu.
- **So với fine-tuning và RAG**: Skills không cần train lại model (khác fine-tuning) và đóng gói *quy trình + code deterministic* (khác RAG chỉ truy hồi tri thức tĩnh). Ẩn dụ chủ đạo: giống **onboarding guide cho nhân viên mới** thay vì "dựng agent riêng cho từng use case".
- **Hướng phát triển tương lai** (Anthropic nêu): để agent tự tạo/sửa/đánh giá skill, và để Skills **bổ trợ MCP server**.

## 2.4 "Skill = trụ cột thứ ba" & tiếp nhận cộng đồng
Nhiều phân tích (Unite.AI, VentureBeat) định vị Skills là **trụ cột thứ ba** cùng MCP và subagents trong stack agentic của Anthropic. **Simon Willison** và giới engineer đánh giá tích cực (blog chuyên gia, **không peer-review**). Về chuẩn hóa: SKILL.md đang được đẩy thành **open standard cross-vendor** (agentskills.io) với adoption ban đầu từ nhiều hãng (theo báo chí công nghệ — nên coi là nguồn thứ cấp cho đến khi có xác nhận sơ cấp từ từng hãng).

## 2.5 Bảo mật Skills
Anthropic cảnh báo trực tiếp: Skills **cấp quyền thực thi code** cho Claude → chỉ dùng skill từ **nguồn tin cậy**; nếu nguồn kém tin cậy phải **audit kỹ** (đọc file bundled, chú ý dependency, resource, và chỉ dẫn kết nối mạng ngoài). Rủi ro: **arbitrary code execution**, **supply-chain** (skill giả/độc), **prompt injection** qua nội dung skill. Đã có preprint học thuật về tấn công bề mặt skill (VD "SkillSafetyBench" arXiv 2605.12015, "SkillsBench" 2602.12670) nhưng **chưa peer-review**.

## 2.6 Best practices tạo skill (tài liệu Anthropic)
- **Start with evaluation**: chạy agent trên task đại diện, tìm chỗ yếu, xây skill *tăng dần* để lấp.
- **Structure for scale**: tách file khi SKILL.md phình; giữ path riêng cho context ít dùng chung để giảm token; nói rõ khi nào Claude nên *chạy* script vs *đọc* làm tài liệu.
- **Think from Claude's perspective**: đặc biệt chăm chút `name`/`description` vì đó là căn cứ trigger skill.
- **Iterate with Claude**: nhờ Claude tự đúc kết cách làm đúng/sai thành skill; khi lệch hướng, yêu cầu self-reflect.

## 2.7 Skills nối với các chủ đề của báo cáo trước
- **Progressive disclosure = context engineering**: chính là hiện thực hóa "just-in-time context" — nạp tri thức đúng lúc, giữ context tối thiểu.
- **Skills = poka-yoke thủ tục**: đóng gói quy trình đã kiểm chứng (SOP) làm "cái phễu chống lỗi", ngăn agent tự ứng biến sai.
- **Ảnh hưởng tới compounding error**: theo H_s(p) ≈ ln(s)/ln(p), việc mã hóa quy trình đúng + code deterministic **nâng step-accuracy p** và loại bỏ các bước dễ sai → tăng theo cấp số nhân độ dài task hoàn thành được đáng tin cậy.

---

# KHUYẾN NGHỊ HÀNH ĐỘNG cho office-auto & ToxAgent

**Giai đoạn 1 — Nền tảng (làm ngay):**
1. **Chuẩn hóa quanh MCP** cho mọi kết nối tool/data; nếu catalog tool lớn, chuyển sang **code-execution-with-MCP** để cắt token (Anthropic demo 98,7%: 150.000 → 2.000 token) và giảm latency. Ngưỡng kích hoạt: khi tool definitions vượt ~10–15k token/lần gọi hoặc >dozens tool.
2. **Đóng gói SOP thành Skills**: với **office-auto**, dùng ngay document-skills (docx/pptx/xlsx/pdf) + skill riêng cho template/brand tổ chức; với **ToxAgent**, mã hóa quy trình phân tích độc chất (VD chuẩn hóa đơn vị liều, tính toán exposure/POD, phân loại GHS, quy trình QA/QC) thành skill có **script deterministic** (phần tính toán nên là code, không phải token generation).

**Giai đoạn 2 — Độ tin cậy:**
3. **Mặc định single-agent + workflow có kiểm soát**; chỉ tách subagent khi subtask thực sự độc lập (VD ToxAgent: song song truy vấn nhiều nguồn dữ liệu độc tính) — theo bài học Cognition/MAST, tránh multi-agent cho luồng ra quyết định tuần tự.
4. **Đo bằng pass^k, không chỉ pass@k**; xây eval-set nội bộ đại diện (poka-yoke: mỗi lỗi phát hiện → thêm/điều chỉnh skill). Dùng hooks (PreToolUse) chặn thao tác nguy hiểm (đọc `.env`, ghi ngoài scope).
5. **Compaction + just-in-time context**: giữ định danh nhẹ (file path, query) thay vì nhồi dữ liệu; bật compaction cho phiên dài.

**Giai đoạn 3 — Mở rộng & interop:**
6. Nếu cần liên thông agent xuyên nhóm/hệ thống, cân nhắc **A2A** (đã dưới Linux Foundation) — nhưng chỉ khi có nhu cầu thật, vì thêm overhead HTTP.
7. **Bảo mật Skills/MCP**: chỉ cài skill/server từ nguồn tin cậy, audit code bundled, scope token tối thiểu (chống confused deputy), tách sandbox cho code execution.

**Ngưỡng đảo chiều quyết định:**
- Nếu eval cho thấy single-agent không đạt do context tràn hoặc task breadth-first lớn → mới nâng lên multi-agent (chấp nhận ~15× token).
- Nếu SWE-bench Pro / benchmark nội bộ chống-nhiễm cho thấy model chọn tụt mạnh trên codebase private → ưu tiên model degrade ít nhất (theo dữ liệu 2026, dòng Claude Opus degrade ít hơn khi chuyển sang repo private).

---

# CAVEATS (mức độ tin cậy)
- **Số liệu leaderboard 7/2026** (SWE-bench Verified/Pro, Terminal-Bench, tên model như Mythos 5/Fable 5/Opus 4.8, GPT-5.x, Gemini 3.x) lấy từ **leaderboard tổng hợp & vendor-reported** (BenchLM, llm-stats, morphllm, Scale SEAL, Local AI Master), **không đồng nhất scaffold** và có thể thay đổi nhanh; một số model dẫn đầu từng bị đình chỉ, và có cáo buộc gian lận (DeepSWE audit) **chưa được Scale AI xác nhận**. Coi là chỉ báo xu hướng, không phải chân lý tuyệt đối.
- **Preprint chưa peer-review** (đánh dấu rõ trong bài): SWE-bench Pro, Terminal-Bench 2.0, tau/tau2-bench, SWE-Lancer, "The Illusion of Diminishing Returns" (đang review ICLR 2026), phần lớn tool-integrated RL (ARTIST, ToolRL, Verl-Tool), và các paper bảo mật MCP/Skills. Dùng làm bằng chứng *độ tin cậy thấp hơn*.
- **Nguồn thứ cấp/báo chí** cho adoption Skills của các hãng (Microsoft/OpenAI/Cursor/GitHub...) và một số mốc phiên bản (ADK 2.0): nên xác minh thêm bằng nguồn sơ cấp của từng hãng.
- **Blog chuyên gia (không peer-review)**: Cognition "Don't Build Multi-Agents", Simon Willison về bảo mật MCP — giá trị thực chiến cao nhưng không phải bằng chứng học thuật.
- **Xung đột dữ liệu**: mốc GA của Strands 1.0 (7/2025 theo phần lớn nguồn, một nguồn ghi 5/2026) — đã chọn 7/2025 theo đa số nguồn nhất quán. A2A: bản thân giao thức công bố 9/4/2025 (Cloud Next) nhưng *donation* cho Linux Foundation là 23/6/2025 (Open Source Summit NA) — hai mốc khác nhau, dễ nhầm.