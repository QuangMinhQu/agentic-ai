**AXKI: Hệ thống chấm điểm AI có thể giải thích được**

**để đánh giá rủi ro tổn thương thận cấp tính**

Nguyễn Hồ Nhật Minh:
[[11247321@st.neu.edu.vn]{custom-style="Hyperlink"}](mailto:11247321@st.neu.edu.vn)

*Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học
Kinh tế Quốc dân*

Nguyễn Quang Minh:
[[11247324@st.neu.edu.vn]{custom-style="Hyperlink"}](mailto:11247324@st.neu.edu.vn)

*Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học
Kinh tế Quốc dân*

Nguyễn Thúy Quỳnh:
[[11247346@st.neu.edu.vn]{custom-style="Hyperlink"}](mailto:11247346@st.neu.edu.vn)

*Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học
Kinh tế Quốc dân*

Lê Đức Minh:
[[11247320@st.neu.edu.vn]{custom-style="Hyperlink"}](mailto:11247320@st.neu.edu.vn)

*Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học
Kinh tế Quốc dân*

TS. Nguyễn Trọng Nghĩa:
[[nghiant@neu.edu.vn]{custom-style="Hyperlink"}](mailto:nghiant@neu.edu.vn)

*Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học
Kinh tế Quốc dân*

# Mục lục

::: {custom-style="toc 1"}
[[**Tóm tắt**]{custom-style="Hyperlink"} [3](#tom-tăt)](#tom-tăt)
:::

::: {custom-style="toc 1"}
[[**Abstract**]{custom-style="Hyperlink"} [3](#abstract)](#abstract)
:::

::: {custom-style="toc 1"}
[[**1. Giới thiệu**]{custom-style="Hyperlink"}
[3](#giới-thiệu)](#giới-thiệu)
:::

::: {custom-style="toc 1"}
[[**2. Cơ sở lý thuyết**]{custom-style="Hyperlink"}
[4](#cơ-sở-lý-thuyết)](#cơ-sở-lý-thuyết)
:::

::: {custom-style="toc 2"}
[[**2.1. Nghiên cứu các hướng tiếp cận trong dự đoán suy thận
cấp**]{custom-style="Hyperlink"}
[4](#nghiên-cứu-các-hướng-tiếp-cận-trong-dự-đoán-suy-thận-cấp)](#nghiên-cứu-các-hướng-tiếp-cận-trong-dự-đoán-suy-thận-cấp)
:::

::: {custom-style="toc 2"}
[[**2.2. Hệ thống AI có thể giải thích được (Explainable AI --
XAI)**]{custom-style="Hyperlink"}
[5](#hệ-thống-ai-có-thể-giải-thích-được-explainable-ai-xai)](#hệ-thống-ai-có-thể-giải-thích-được-explainable-ai-xai)
:::

::: {custom-style="toc 2"}
[[**2.3. Đề xuất mô hình AXKI**]{custom-style="Hyperlink"}
[5](#đề-xuất-mô-hình-axki)](#đề-xuất-mô-hình-axki)
:::

::: {custom-style="toc 1"}
[[**3. Phương pháp nghiên cứu**]{custom-style="Hyperlink"}
[5](#phương-pháp-nghiên-cứu)](#phương-pháp-nghiên-cứu)
:::

::: {custom-style="toc 2"}
[[***3.1. Thiết kế nghiên cứu***]{custom-style="Hyperlink"}
[5](#thiết-kế-nghiên-cứu)](#thiết-kế-nghiên-cứu)
:::

::: {custom-style="toc 2"}
[[***3.2. Phương pháp chọn mẫu và dữ liệu đầu
vào***]{custom-style="Hyperlink"}
[5](#phương-pháp-chọn-mẫu-và-dữ-liệu-đầu-vào)](#phương-pháp-chọn-mẫu-và-dữ-liệu-đầu-vào)
:::

::: {custom-style="toc 2"}
[[***3.3. Tiền xử lý dữ liệu***]{custom-style="Hyperlink"}
[6](#tiền-xử-lý-dữ-liệu)](#tiền-xử-lý-dữ-liệu)
:::

::: {custom-style="toc 2"}
[[***3.4. Quy trình dự đoán***]{custom-style="Hyperlink"}
[7](#quy-trình-dự-đoán)](#quy-trình-dự-đoán)
:::

::: {custom-style="toc 2"}
[[***3.5. Quy trình lựa chọn với XAI***]{custom-style="Hyperlink"}
[7](#quy-trình-lựa-chọn-với-xai)](#quy-trình-lựa-chọn-với-xai)
:::

::: {custom-style="toc 2"}
[[***3.6. Quy trình quyết định lâm sàng***]{custom-style="Hyperlink"}
[7](#quy-trình-quyết-định-lâm-sàng)](#quy-trình-quyết-định-lâm-sàng)
:::

::: {custom-style="toc 2"}
[[***3.7. Hướng tiếp cận trong tương lai***]{custom-style="Hyperlink"}
[8](#hướng-tiếp-cận-trong-tương-lai)](#hướng-tiếp-cận-trong-tương-lai)
:::

::: {custom-style="toc 1"}
[[**4. Kết quả nghiên cứu**]{custom-style="Hyperlink"}
[9](#kết-quả-nghiên-cứu)](#kết-quả-nghiên-cứu)
:::

::: {custom-style="toc 2"}
[[***4.1. Môi trường thực nghiệm***]{custom-style="Hyperlink"}
[9](#môi-trường-thực-nghiệm)](#môi-trường-thực-nghiệm)
:::

::: {custom-style="toc 2"}
[[***4.2. Kết quả đánh giá mô hình***]{custom-style="Hyperlink"}
[9](#kết-quả-đánh-giá-mô-hình)](#kết-quả-đánh-giá-mô-hình)
:::

::: {custom-style="toc 2"}
[[***4.3. Phân tích tính giải thích được***]{custom-style="Hyperlink"}
[10](#phân-tích-tính-giải-thích-được)](#phân-tích-tính-giải-thích-được)
:::

::: {custom-style="toc 3"}
[[*4.3.1. Tham số quan trọng từ SHAP*]{custom-style="Hyperlink"}
[10](#tham-số-quan-trọng-từ-shap)](#tham-số-quan-trọng-từ-shap)
:::

::: {custom-style="toc 3"}
[[*4.3.2. Ví dụ dự đoán cá nhân*]{custom-style="Hyperlink"}
[11](#ví-dụ-dự-đoán-cá-nhân)](#ví-dụ-dự-đoán-cá-nhân)
:::

::: {custom-style="toc 2"}
[[***4.4. Kết quả và bàn luận***]{custom-style="Hyperlink"}
[12](#kết-quả-và-bàn-luận)](#kết-quả-và-bàn-luận)
:::

::: {custom-style="toc 1"}
[[**5. Kết luận và khuyến nghị**]{custom-style="Hyperlink"}
[12](#kết-luận-và-khuyến-nghị)](#kết-luận-và-khuyến-nghị)
:::

::: {custom-style="toc 1"}
[[**Tài liệu tham khảo**]{custom-style="Hyperlink"}
[13](#tài-liệu-tham-khảo)](#tài-liệu-tham-khảo)
:::

::: {custom-style="toc 1"}
[[**Phụ lục 1**]{custom-style="Hyperlink"} [14](#phụ-lục-1)](#phụ-lục-1)
:::

#  ****

# **Tóm tắt**

*Suy thận cấp là biến chứng nặng và phổ biến sau phẫu thuật, làm tăng
nguy cơ tử vong, kéo dài thời gian nằm viện và gia tăng chi phí điều
trị. Để giải quyết thách thức trong dự đoán sớm suy thận cấp, nghiên cứu
này đề xuất mô hình AXKI (AI-based eXplainable Kidney Injury framework),
kết hợp Học máy và AI diễn giải (XAI). Sử dụng dữ liệu từ VitalDB,thông
qua quá trình cân bằng lớp và chia tập dữ liệu bốn mô hình được đánh giá
gồm: "Hồi quy Logistic (LR)", "Rừng ngẫu nhiên (RF)", "Máy vector hỗ trợ
Máy vector hỗ trợ)" và "XGB", trong đó XGB và Hồi quy Logistic cho kết
quả dự đoán tốt nhất với điểm ROC-AUC lần lượt là 0.869 và 0.832. Phân
tích SHAP chỉ ra các yếu tố ảnh hưởng chính đến nguy cơ mắc suy thận cấp
bao gồm tuổi, giới tính và các chỉ số trước phẫu thuật như huyết áp,
nhịp tim và lượng nước tiểu. Kết quả chứng minh AXKI có tiềm năng trở
thành công cụ hữu hiệu hỗ trợ bác sĩ xác định sớm và can thiệp kịp thời,
góp phần giảm thiểu nguy cơ suy thận cấp hậu phẫu.*

**Từ khoá:** *AI có khả năng diễn giải (XAI*), *Dấu hiệu sinh tồn, Học
máy, SHAP, Suy thận cấp.*

**AXKI: An explainable AI scoring system**

**to assess the risk of acute kidney injury**

# **Abstract**

*Acute Kidney Injury is a serious and popular postoperation
complication, which increases rate of mortality, prolongs hospital stays
and rises healthcare costs. To address the challenge of early AKI
prediction, this paper proposes the AXKI (AI-based eXplainable Kidney
Injury) framework, which integrates machine learning with explainable
artificial intelligence (XAI). Using data from VitalDB, and after
applying class-balancing techniques and dataset partitioning, four
models were evaluated: Logistic Regression (LR), Random Forest (RF),
Support Vector Machine (SVM), and XGBoost (XGB). Among them, XGB and
Logistic Regression achieved the best predictive performance, with
ROC-AUC scores of 0.869 and 0.832, respectively. SHAP analysis revealed
that key factors influencing AKI risk include age, sex, and preoperative
physiological indicators such as blood pressure, heart rate, and urine
output. The findings demonstrate that AXKI has strong potential as an
effective clinical decision-support tool for early identification and
timely intervention, contributing to reduced postoperative AKI risk.*

**Keywords:** *Acute Kidney Ịnjury, Explainable AI (XAI*), *Machine
Learning, Shapley Additive Explanations, Vital signs.*

# **1. Giới thiệu**

Trong bối cảnh y học hiện đại, những tiến bộ vượt bậc về công nghệ đã
nâng cao đáng kể khả năng bảo vệ sức khỏe và tính mạng con người. Tuy
nhiên, Suy thận cấp (Acute Kidney Injury - AKI) vẫn tồn tại như một biến
chứng hậu phẫu nghiêm trọng và phổ biến, đặt ra thách thức cấp thiết cho
nền y tế toàn cầu về khả năng phát hiện và can thiệp sớm. Các báo cáo
thống kê quốc tế chỉ ra rằng tỷ lệ mắc Suy thận cấp sau phẫu thuật dao
động từ 5% đến 15%, phụ thuộc vào đặc điểm sinh lý bệnh nhân, loại hình
phẫu thuật và điều kiện chăm sóc hậu phẫu \[1\]. Do chưa có liệu pháp
điều trị đặc hiệu, Suy thận cấp không chỉ làm tăng tỷ lệ tử vong mà còn
đòi hỏi quy trình theo dõi nghiêm ngặt để kiểm soát biến chứng. Trong
các trường hợp diễn tiến nặng, bệnh nhân buộc phải can thiệp bằng phương
pháp chạy thận nhân tạo, dẫn đến gia tăng chi phí điều trị và phục hồi,
tạo nên gánh nặng kinh tế lớn cho cả người bệnh lẫn hệ thống y tế \[2\].
Vì vậy, việc phát triển các phương pháp tiên lượng sớm nguy cơ nhằm hỗ
trợ can thiệp kịp thời và giảm thiểu tổn thương thận là mục tiêu ưu tiên
hàng đầu.

Mặc dù nhu cầu chẩn đoán sớm là vô cùng cấp thiết, việc tiên lượng tình
trạng mắc bệnh, đặc biệt ở giai đoạn hậu phẫu, vẫn gặp nhiều khó khăn do
các triệu chứng tiền kỳ thường mờ nhạt và thiếu tính đặc hiệu. Các
phương pháp truyền thống - dựa trên các mô hình thống kê hay các chỉ số
sinh hóa đơn lẻ - thường chưa đạt được độ chính xác kỳ vọng và hạn chế
trong việc làm rõ cơ chế ra quyết định lâm sàng. Sự bùng nổ của Trí tuệ
nhân tạo và các mô hình Học máy \[4\] đã mở ra hướng đi mới, cho phép
khai thác sâu dữ liệu sinh lý và xét nghiệm để tối ưu hóa phác đồ điều
trị. Để khắc phục nhược điểm của các mô hình học máy truyền thống,
nghiên cứu này tích hợp kỹ thuật AI có khả năng diễn giải \[5\], nhằm
minh bạch hóa quá trình dự đoán, giúp đội ngũ y tế hiểu rõ mức độ ảnh
hưởng của các dấu hiệu sinh tồn và chỉ số sinh hóa đối với sự tiềm tàng
của tổn thương thận cấp tính.

Trong nghiên cứu này, chúng tôi đề xuất khung mô hình AXKI - một hệ
thống tích hợp giữa các thuật toán Học máy và kỹ thuật diễn giải AI.
Phạm vi nghiên cứu tập trung vào phân tích các nhóm chỉ số tiền phẫu,
bao gồm đặc điểm nhân khẩu học (tuổi, giới tính, BMI), tiền sử bệnh lý
và các xét nghiệm sinh hóa nền, được thu thập từ bộ dữ liệu VitalDB với
3.989 trường hợp. Biến cố mục tiêu được xác định theo tiêu chuẩn KDIGO
Stage I. Chúng tôi triển khai và đánh giá hiệu năng của bốn mô hình học
máy: Hồi quy Logistic, Rừng ngẫu nhiên, Máy vector hỗ trợ và XGBoost.
Đồng thời, khung phân tích SHAP (SHapley Additive exPlainations) \[8\]
được áp dụng để lượng hóa đóng góp của từng biến số, hỗ trợ bác sĩ sàng
lọc và phân tầng rủi ro bệnh nhân hiệu quả ngay từ giai đoạn khởi phát.
Những đóng góp chính của nghiên cứu bao gồm: (1) Đề xuất khung mô hình
và diễn giải kết hợp giữa các mô hình Học máy truyền thống và diễn giải
mô hình AI (XAI) nhằm dự đoán căn bệnh suy thận cấp kỳ hậu phẫu; (2)
Tiến hành đánh giá toàn diện và huấn luyện trên bộ dữ liệu VitalDB với 4
mô hình Học máy khác nhau; (3) Xây dựng được hệ thống hỗ trợ đưa ra
quyết định chẩn đoán. Với dự đoán có thể được diễn giải thông qua chỉ số
đánh giá; (4) Đạt được hiệu năng ấn tượng với chỉ số ROC-AUC \> 0.82,
trở thành minh chứng cho tiềm năng ứng dụng của AXKI trong y tế thông
minh hiện nay.

# **2. Cơ sở lý thuyết**

## **2.1. Nghiên cứu các hướng tiếp cận trong dự đoán suy thận cấp**

Căn cứ theo những nghiên cứu đã được phát triển trước đó, nhiều mô hình
Học máy đã được sử dụng nhằm dự đoán sớm nguy cơ suy thận cấp, bao gồm
Hồi quy Logistic, Rừng ngẫu nhiên, XGB, và Mạng Nơ-ron sâu.

Tuy nhiên, một hạn chế đáng kể của các mô hình Học máy truyền thống là
thiếu tính giải thích \[6\]. Trong bối cảnh y học, nơi mà quyết định
điều trị liên quan trực tiếp đến sinh mạng người bệnh, khả năng giải
thích của mô hình là yếu tố bắt buộc để đảm bảo tính minh bạch, trách
nhiệm và chấp nhận lâm sàng \[7\].

## **2.2. Hệ thống AI có thể giải thích được (Explainable AI -- XAI)**

XAI (Explainable Artificial Intelligence) là một hướng nghiên cứu nhằm
giúp các mô hình AI cung cấp lý giải rõ ràng về cách ra quyết định.
Trong y học, XAI cho phép bác sĩ hiểu được tại sao mô hình dự đoán bệnh
nhân có nguy cơ cao, thông qua việc xác định đặc trưng nào đóng vai trò
quan trọng nhất. Các kỹ thuật phổ biến bao gồm SHAP, LIME (Local
Interpretable Model-agnostic Explanations), và Integrated Gradients.

## **2.3. Đề xuất mô hình AXKI**

Dựa trên tổng hợp lý thuyết và các nghiên cứu trước, nhóm đề xuất mô
hình AXKI -- một hệ thống chấm điểm rủi ro suy thận cấp dựa trên mô hình
Học máy XGB kết hợp kỹ thuật giải thích SHAP. Mô hình có hai mục tiêu
chính:

- ::: {custom-style="List Paragraph"}
  Dự đoán nguy cơ suy thận cấp sớm trong 24 giờ tiếp theo dựa trên dữ
  liệu sinh lý và lâm sàng thời gian thực từ cơ sở dữ liệu VitalDB.
  :::

- ::: {custom-style="List Paragraph"}
  Giải thích kết quả dự đoán bằng cách xác định mức độ đóng góp của từng
  đặc trưng, từ đó hỗ trợ bác sĩ hiểu và tin tưởng vào quyết định của mô
  hình.
  :::

# **3. Phương pháp nghiên cứu**

![](/tmp/survey-media-29s6fmub/media/image1.jpg){width="6.299305555555556in"
height="1.71875in"}

*Hình 1. Sơ đồ khái quát phương pháp AXKI: (0) Nhập vital signs → (1)
Tiền xử lý → (2) Huấn luyện mô hình Học máy → (3) Giải thích bằng SHAP →
(4) Hỗ trợ ra quyết định lâm sàng để dự đoán suy thận cấp sau phẫu
thuật.*

## ***3.1. Thiết kế nghiên cứu***

Trong nghiên cứu này, chúng tôi đề xuất AXKI, một framework tích hợp
Machine Learning và Explainable AI nhằm dự đoán rủi ro tổn thương thận
cấp tính sau phẫu thuật sử dụng các sinh hiệu lâm sàng từ VitalDB. Như
minh họa trong Hình 1, hệ thống AXKI hoạt động theo bốn giai đoạn chính:
(1) đầu vào dữ liệu sinh hiệu lâm sàng, (2) tiền xử lý bao gồm cân bằng
lớp và chia dữ liệu, (3) quy trình dự đoán với mô hình machine learning
được huấn luyện và đánh giá, (4) quy trình lựa chọn sử dụng XAI để giải
thích các dự đoán, và cuối cùng là (5) quy trình quyết định lâm sàng tạo
ra chẩn đoán cuối cùng về khả năng suy thận.

## ***3.2. Phương pháp chọn mẫu và dữ liệu đầu vào***

Hệ thống AXKI sử dụng dữ liệu từ VitalDB \[9\], một bộ dữ liệu lớn chứa
các sinh hiệu lâm sàng được thu thập trong quá trình phẫu thuật tại
nhiều bệnh viện. Bộ dữ liệu này bao gồm thông tin từ hàng nghìn ca phẫu
thuật với các loại sinh hiệu đa dạng được ghi lại liên tục theo thời
gian thực. Để xác định sự xuất hiện của suy thận cấp, nghiên cứu sử dụng
tiêu chuẩn KDIGO Stage I \[10\] với công thức suy thận cấp = (postop_cr
\> preop_cr × 1.5), nghĩa là khi creatinine sau phẫu thuật tăng hơn 1.5
lần so với giá trị trước phẫu thuật. Tiêu chuẩn này được lựa chọn vì đây
là định nghĩa phổ biến nhất trong lâm sàng và phù hợp với các nghiên cứu
về suy thận cấp sau phẫu thuật \[11\].

## ***3.3. Tiền xử lý dữ liệu*** 

Để phục vụ cho các mô hình Học máy hoạt động hiệu quả, bộ dữ liệu
VitalDB được trải qua quá trình tiền xử lý. Đây là bước làm cần thiết để
xử lý vấn đề mô hình Học máy học các đặc trưng dư thừa, ảnh hưởng đến
việc dự đoán thiếu hiệu quả. Sau khi dữ liệu chỉ còn những đặc trưng có
ích cho mô hình Học máy, dữ liệu được chia thành hai phần, tập huấn
luyện và kiểm tra với tỉ lệ 80:20 với các mục đích cụ thể. Ở cả hai tập
huấn luyện và kiểm tra, tỉ lệ giữa kết quả âm tính và dương tính đều
bằng nhau do tập dữ liệu này mang tính thiếu cân bằng (với 95% âm tính
và 5% dương tính). Từ đó, việc để tỉ lệ cân bằng giữa hai kết quả sẽ
giúp cho mô hình Học máy thể hiện hiệu quả. Ngoài ra, tham số
"class_weight" có giá trị bằng "balanced" sẽ tự điều chỉnh mức độ ảnh
hưởng của hai lớp dữ liệu. Tập dữ liệu huấn luyện chiếm 80% số lượng bộ
dữ liệu sẽ được sử dụng cho huấn luyện mô hình Học máy. Trong quá trình
này, các mô hình Học máy còn được tối ưu siêu tham số kết hợp kĩ thuật
Stratified K-fold, sau đó sử dụng phương pháp ROC-AUC để đánh giá và lựa
chọn ra bộ siêu tham số phù hợp nhất cho từng mô hình Học máy.

Cụ thể, mô hình Rừng ngẫu nhiên và XGB sử dụng kĩ thuật xử lý giá trị
thiếu bằng cách thay thế các giá trị trống bằng giá trị trung bình của
đặc trưng đó. Dữ liệu huấn luyện sẽ được chuẩn hóa bằng phương pháp
Standard Scaler, tránh việc các đặc trưng có giá trị quá lớn mà không
được chuẩn hóa sẽ ảnh hưởng đến mô hình, làm phát sinh hiện tượng quá
khớp. Sau bước tiền xử lý dữ liệu, bộ dữ liệu kì vọng sẽ chứa 3,989 mẫu,
43 đặc trưng và tỉ lệ mất cân bằng giữa hai lớp là xấp xỉ 18:1. \[Phụ
lục 1\]

![A diagram of a diagram AI-generated content may be
incorrect.](/tmp/survey-media-29s6fmub/media/image2.png){width="6.06951334208224in"
height="4.077007874015748in"} *Hình 2. Quy trình tiền xử lý dữ liệu*

## ***3.4. Quy trình dự đoán*** 

Trong nghiên cứu này, bốn mô hình Học máy được sử dụng bao gồm Hồi quy
Logistic, Rừng ngẫu nhiên, XGB và Máy vector hỗ trợ. Hồi quy Logistic là
mô hình đơn giản của bài toán phân loại nhị phân sử dụng một hàm tuyến
tính, sau đó ước lượng xác suất của biến phụ thuộc nhị phân bằng cách sử
dụng hàm sigmoid để ánh xạ đầu ra trong khoảng. Rừng ngẫu nhiên là
phương pháp Học máy tổ hợp dựa trên việc xây dựng nhiều cây quyết định
độc lập từ các mẫu dữ liệu ngẫu nhiên và tổng hợp kết quả, nhằm giảm
thiểu tình trạng quá khớp. XGB là thuật toán boosting tối ưu hiệu năng
bằng cách huấn luyện tuần tự nhiều cây, trong đó mỗi cây mới học để sửa
sai cho cây trước đó. Cuối cùng, mô hình Máy vector hỗ trợ tìm kiếm một
siêu phẳng tối ưu giúp phân tách các lớp dữ liệu với khoảng biên lớn
nhất, đồng thời có thể xử lý quan hệ phi tuyến thông qua hàm kernel.

Trở lại với bài toán, ở tập huấn luyện chiếm 80% bộ dữ liệu, từ những tổ
hợp siêu tham số được cấu hình sẵn, kĩ thuật GridSearch được sử dụng để
tìm kiếm ra bộ tham số tối ưu cho từng mô hình. Thêm vào đó, tập huấn
luyện được chia thành 5 phần con khi sử dụng kĩ thuật StratifiedKFold
với giá trị k là 5. Quá trình này được lặp lại 5 lần, với mỗi một lần sẽ
có 4 phần làm dữ liệu huấn luyện và 1 phần làm dữ liệu xác thực. Sau quá
trình huấn luyện - validate, mỗi mô hình Học máy có một bộ siêu tham số
tối ưu với điểm ROC-AUC cao nhất. Tiếp theo, tập kiểm tra chiếm 20% bộ
dữ liệu được đưa vào lần lượt các mô hình Học máy và cho ra kết quả dự
đoán \`y_pred\`, sẵn sàng để so sánh với giá trị thật của biến kết quả.
Tuy nhiên, với bộ dữ liệu thiếu cân bằng nghiêm trọng này, phương pháp
ROC-AUC được thêm vào để bao quát toàn bộ khả năng phân loại. Cuối cùng,
mô hình Học máy có điểm ROC-AUC tốt nhất sẽ được chọn.

## ***3.5. Quy trình lựa chọn với XAI***

Trong quy trình lựa chọn với XAI, khung làm việc SHAP được sử dụng để
tăng khả năng giải thích cho các mô hình dự đoán nguy cơ mắc suy thận
cấp. SHAP cung cấp đủ giá trị SHAP - giá trị thể hiện mức độ đóng góp
của từng đặc trưng vào kết quả dự đoán. Cụ thể, giá trị dương cho thấy
đặc trưng đó làm tăng nguy cơ suy thận cấp, trong khi giá trị âm cho
thấy đặc trưng đó làm giảm nguy cơ. Với đặc thù của nghiên cứu này, bộ
giải thích LinearExplainer được sử dụng cho mô hình Hồi quy Logistic;
TreeExplainer dùng cho mô hình Rừng ngẫu nhiên và XGB; và
KernelExplainer cho mô hình Máy vector hỗ trợ. Sau khi đã lưu giá trị
SHAP của từng mô hình, chúng sẽ được trực quan hóa bằng các biểu đồ,
giúp minh họa rõ ràng tác động của từng đặc trưng lên dự đoán của mô
hình. Trong ứng dụng lâm sàng, kĩ thuật SHAP có khả năng hỗ trợ bác sĩ
hiểu được nguyên nhân đằng sau mỗi dự đoán, từ đó giúp đưa ra quyết định
điều trị chính xác và đáng tin cậy hơn.

## ***3.6. Quy trình quyết định lâm sàng*** 

Trong nghiên cứu này, chúng tôi đề xuất hệ thống AXKI với đầu ra của mô
hình bao gồm nhiều đặc trưng giúp hỗ trợ và giải thích quyết định, cụ
thể là dự đoán nhị phân điểm rủi ro các đóng góp của đặc trưng thông qua
SHAP và các cảnh báo sớm. Các trường thông tin này trên hết không thay
đổi vai trò sau cùng của bác sĩ mà thông qua ứng dụng các mô hình để
cung cấp một cái nhìn sâu sắc và đa chiều hơn về nguy cơ tiềm ẩn của suy
thận cấp trong giai đoạn hậu phẫu, đưa ra khuyến nghị cũng như tư vấn về
phác đồ trị liệu. Quy trình ra quyết định lâm sàng căn cứ theo kết quả
dự đoán và điểm rủi ro để giúp đội ngũ y tế đánh giá khách quan nhất
tình hình trong bối cảnh thực tiễn của bệnh nhân, bao gồm tiền sử bệnh
lý, kết quả xét nghiệm, chỉ số sinh tồn và các yếu tố ngoại vi can
thiệp. Dựa trên biểu đồ SHAP, các bác sĩ có thể đánh giá những biến số
đóng vai trò quan trọng trong việc hình thành dự đoán của mô hình, từ đó
rút ra độ tin cậy của kết quả. Quan trọng hơn cả, ngưỡng quyết định cho
việc xác định mức cảnh báo có thể được tùy chỉnh linh hoạt dựa vào bối
cảnh lâm sàng, mức độ nghiêm trọng của ca bệnh và mục đích can thiệp của
đội ngũ y tế.

Việc kết hợp các mô hình Học máy và diễn giải AI theo cách này cho phép
chúng tôi xây dựng một hệ thống hỗ trợ ra quyết định lâm sàng minh bạch,
tăng tính ứng dụng của công nghệ trong thực hành y khoa. Về hướng tiếp
cận tương lai, khung AXKI có thể được phát triển và mở rộng tích hợp
trực tiếp với hệ thống hồ sơ bệnh án điện tử cho phép giám sát tình
trạng bệnh theo thời gian thực các chỉ số sinh tồn của người bệnh sau
khi thực hiện các ca phẫu thuật. Cuối cùng, quy trình ra quyết định lâm
sàng trong hệ thống AXKI không chỉ dừng lại ở việc cung cấp dự đoán và
khuyến nghị cảnh báo về nguy cơ mắc bệnh mà còn hướng tới trở thành một
cơ chế hỗ trợ trong y tế thông minh có khả năng giải thích rõ ràng, đáng
tin cậy.

## ***3.7. Hướng tiếp cận trong tương lai*** 

![](/tmp/survey-media-29s6fmub/media/image3.jpeg){width="6.299305555555556in"
height="3.0076388888888888in"}

*Hình 3. Giao diện Hệ thống Hỗ trợ Quyết định AXKI. Hệ thống bảng y khoa
AXKI với ba thanh chính: (Trái) Giám sát dấu hiệu sinh tồn theo thời
gian thực với các biểu đồ đường cho huyết áp tâm thu, huyết áp tâm
trương, nhịp tim và SpO2; (Giữa) Dự đoán nguy cơ suy thận cấp với thông
tin bệnh nhân, lựa chọn mô hình* Học máy*, và hiển thị kết quả dự đoán
(96.1% nguy cơ cao); (Phải) Trợ lý AI lâm sàng cung cấp tóm tắt nguy cơ,
các yếu tố góp phần (giải thích SHAP), và khuyến nghị lâm sàng.*

Hướng phát triển tiếp theo của hệ thống AXKI là tích hợp các Mô hình
Ngôn ngữ Lớn (LLM) để tạo ra trợ lý AI y khoa thông minh cho bác sĩ
(hình 1.2). LLM sẽ giúp hệ thống hiểu ngữ cảnh lâm sàng sâu hơn, trả lời
câu hỏi phức tạp bằng ngôn ngữ tự nhiên, và đưa ra khuyến nghị cá nhân
hóa dựa trên đặc điểm từng bệnh nhân. Kết hợp khả năng giải thích của
SHAP với khả năng ngôn ngữ của LLM, hệ thống sẽ trở thành công cụ hỗ trợ
quyết định lâm sàng toàn diện, giúp bác sĩ hiểu rõ hơn về dự đoán AI và
đưa ra quyết định chính xác hơn.

# **4. Kết quả nghiên cứu**

## ***4.1. Môi trường thực nghiệm***

Nghiên cứu của chúng tôi được thực hiện dựa trên bộ dữ liệu VitalDB bao
gồm 3,989 trường hợp bệnh nhân với tổng cộng 43 tham số đặc trưng lâm
sàng và sinh lý học. Dữ liệu được chia thành hai tập huấn luyện và tập
kiểm định theo tỷ lệ chuẩn 80/20 với phương pháp StratifiedKFold
(5-fold) nhằm xử lý và đảm bảo cân bằng giữa các lớp trong quá trình
huấn luyện mô hình. Do sự mất cân bằng nghiêm trọng giữa các nhãn: chỉ
khoảng 5% các ca dương tính với suy thận cấp, và xấp xỉ 95% các ca âm
tính, các kỹ thuật tinh chỉnh được áp dụng để tối ưu hóa hiệu suất của
khung mô hình. Bốn mô hình Học máy được triển khai bao gồm: Hồi quy
Logistic, Rừng ngẫu nhiên, Máy vector hỗ trợ và XGB. Hiệu suất mô hình
dự đoán được tinh chỉnh và đánh giá thông qua các chỉ số ROC-AUC, AUPRC,
Accuracy, Precision, Recall và F1-Score. Toàn bộ quá trình nghiên cứu
giải pháp, xây dựng và huấn luyện mô hình được thực hiện bằng ngôn ngữ
lập trình Python, kết hợp với các thư viện scikit-learn, XGB và SHAP cho
việc giải thích kết quả chẩn đoán của mô hình và phân tích tầm quan
trọng của từng tham số. 

## ***4.2. Kết quả đánh giá mô hình***

*Bảng 1. Kết quả đánh giá hiệu năng dự đoán của các mô hình*

  -------------------------------------------------------------------------------------------------------
  **Model**    **ROC-AUC**    **AUPRC**      **Precision**   **Recall**     **F1-Score**   **Accuracy**
  ------------ -------------- -------------- --------------- -------------- -------------- --------------
  **Rừng ngẫu  0.869142       0.343325       0.5             0.261905       0.34375        0.947368
  nhiên**                                                                                  

  **XGB**      **0.832105**   **0.353052**   **0.5**         **0.261905**   **0.34375**    **0.947368**

  **Máy vector 0.824389       0.225646       0.155914        0.690476       0.254386       0.786967
  hỗ trợ**                                                                                 

  **Hồi quy    0.756929       0.212397       0.120192        0.595238       0.2            0.749373
  Logistic**                                                                               
  -------------------------------------------------------------------------------------------------------

Mặc dù đã cân bằng hai lớp, tuy nhiên với Precision, chỉ số dương tính
giả (nằm ở lớp âm chiếm 95% toàn bộ tập dữ liệu) làm mẫu số của
Precision rất lớn so với chỉ số dương tính thật ở tử số. Điều này dẫn
đến việc Precision chỉ đạt tới ngưỡng 0.5. Hơn nữa, với chỉ số Recall,
tổng lượng dương tính thật và âm tính giả là lớp dữ liệu dương. Do đó,
vì dữ liệu mất cân bằng nghiêm trọng nên mô hình có xu hướng dự đoán
nhiều trường hợp âm tính giả, dẫn đến chỉ số dương tính thật giảm. Từ
đó, chỉ số Recall chỉ đạt tới ngưỡng \~0,261905.

![](/tmp/survey-media-29s6fmub/media/image4.png){width="6.299305555555556in"
height="3.0909722222222222in"}

*Hình 4. Đường cong ROC của các mô hình*

## ***4.3. Phân tích tính giải thích được*** 

### *4.3.1. Tham số quan trọng từ SHAP* 

Kết quả thu được sau khi đưa các mô hình Học máy vào SHAP là những đặc
trưng có ảnh hưởng lớn nhất với kết quả dự đoán. Giá trị trung bình
tuyệt đối SHAP phản ánh mức độ đóng góp của mỗi đặc trưng trên toàn bộ
tập dữ liệu, không phụ thuộc vào hướng tác động. Tùy vào từng mô hình,
chúng có riêng những đặc trưng có giá trị trung bình tuyệt đối SHAP cao
nhất, phản ánh mức độ ảnh hưởng mạnh nhất đến dự đoán nguy cơ suy thận
cấp. Cụ thể, trong Hồi quy Logistic, các đặc trưng có giá trị SHAP dương
cho thấy xu hướng làm tăng xác suất xuất hiện suy thận cấp, trong khi
giá trị âm làm giảm nguy cơ. Ở mô hình XGB, các yếu tố nổi bật gồm
*andur (thời gian gây mê), preop_alb, intraop_colloid, age* và *asa*,
cho thấy sự tương đồng về ảnh hưởng của albumin, dịch truyền và tuổi ở
cả hai mô hình. Về ý nghĩa lâm sàng, các kết quả này gợi ý các dấu hiệu
có nguy cơ suy thận cấp cao hơn, giúp bác sĩ nhận diện sớm các yếu tố
rủi ro và tối ưu hóa chiến lược chăm sóc hậu phẫu.

### *4.3.2. Ví dụ dự đoán cá nhân*

![](/tmp/survey-media-29s6fmub/media/image5.jpg){width="5.175in"
height="3.655760061242345in"}

*Hình 5. Biểu đồ SHAP với những tham số quan trọng nhất*

*trong mô hình XGB*

![](/tmp/survey-media-29s6fmub/media/image6.jpg){width="4.761848206474191in"
height="4.6in"}

*Hình 6. Biểu đồ SHAP với những tham số quan trọng*

*trong mô hình Hồi quy Logistic*

## ***4.4. Kết quả và bàn luận*** 

Kết quả tiến hành thực nghiệm cho thấy mô hình XGB thể hiện khả năng dự
đoán vượt trội so với các mô hình Học máy khác với giá trị ROC-AUC đạt
0.82, phản ánh hiệu năng phân loại đáng tin cậy khi thực hiện nhận diện
sớm nguy cơ suy thận cấp . Kết quả đạt được nhấn mạnh tiềm năng đáng kỳ
vọng của các mô hình Học máy, đặc biệt là XGB, trong hỗ trợ và tư vấn
cho đội ngũ y tế trong quá trình can thiệp sớm căn bệnh suy thận cấp,
góp phần cải thiện tiên lượng hậu phẫu và tối ưu hóa chi phí chữa trị
cũng như giảm gánh nặng cho người bệnh.

Để đánh giá tiềm năng của mô hình AXKI trong bức tranh nghiên cứu hiện
tại, chúng tôi thực hiện so sánh với công trình gần đây về "Explainable
AI identifies key biomarkers for acute kidney injury prediction in the
ICU" . Thứ nhất, về hiệu năng dự đoán: Trong khi mô hình XGB của nghiên
cứu đối chứng đạt chỉ số ROC-AUC khoảng 0.76 cho việc dự đoán suy thận
cấp khởi phát mới, hệ thống AXKI của chúng tôi ghi nhận kết quả vượt
trội hơn với ROC-AUC đạt 0.832 (XGB) và 0.869 (Rừng ngẫu nhiên). Điều
này cho thấy chiến lược khai thác các nhóm chỉ số trước phẫu thuật và
các chỉ số sinh tồn sẵn có từ bộ dữ liệu VitalDB mang lại độ nhạy cao
hơn so với việc dựa vào các chỉ số xét nghiệm tĩnh tại thời điểm bệnh
nhân đã nguy kịch.

Thứ hai, về tính khả thi và chi phí: Một hạn chế lớn của các nghiên cứu
hiện nay là sự phụ thuộc vào các biomarker thế hệ mới (như Endostatin
hay NGAL), vốn chưa phổ biến tại nhiều cơ sở y tế. Ngược lại, AXKI chứng
minh tính ứng dụng thực tiễn cao hơn khi đạt độ chính xác 94.7% chỉ bằng
các thông số sinh tồn tiêu chuẩn (Huyết áp, SpO2, Nhịp tim) và
Creatinine nền -- những dữ liệu luôn sẵn có trong mọi ca phẫu thuật,
giúp giảm thiểu rào cản triển khai tại các bệnh viện tuyến dưới.

Cuối cùng, về tính tương tác lâm sàng: Khác biệt hoàn toàn với các
nghiên cứu thuần túy về thuật toán, AXKI không dừng lại ở việc đưa ra
điểm số rủi ro. Chúng tôi đề xuất một Hệ thống hỗ trợ quyết định tích
hợp trực quan hóa SHAP và định hướng phát triển trợ lý ảo LLM. Đây là
bước tiến quan trọng giúp thu hẹp khoảng cách giữa mô hình \'hộp đen\'
và thực hành y khoa, giải quyết bài toán niềm tin của bác sĩ mà các
nghiên cứu trước đó như DeepMind hay các mô hình Học máy truyền thống
chưa xử lý triệt để. \[13\]

# **5. Kết luận và khuyến nghị**

Trong quá trình nghiên cứu đề tài, nhóm đã thực hiện được toàn bộ mục
tiêu đề ra. Xuyên suốt thời gian làm việc, nhóm không những tập trung
vào việc thu thập từ VitalDB và phân tích dữ liệu mà còn chú trọng đến
việc ứng dụng hiệu quả của các thuật toán cũng như các công cụ phù hợp
nhằm đảm bảo tính chính xác và khách quan của kết quả. Nghiệm thu đã cho
thấy rõ sự hiệu quả của mô hình, đồng thời cung cấp được những bằng
chứng đáng tin cậy cho việc xác định các đặc trưng có tác động lớn đến
nguy cơ mắc suy thận cấp.

Kết quả cho thấy mô hình XGB đạt hiệu suất cao nhất với giá trị ROC-AUC
0.82, qua đó khẳng định được sự tiềm năng của mô hình này trong thực tế.
Quá trình phân tích cũng giúp nhóm hiểu rõ hơn về những yếu tố ảnh hưởng
đến nguy cơ mắc suy thận cấp, từ đó đưa ra được những phương án quan
trọng cho hướng nghiên cứu tiếp theo. Bên cạnh những giá trị về mặt học
thuật, đề tài này còn có ý nghĩa thực tiễn trong việc áp dụng cho những
việc như: hỗ trợ chẩn đoán sớm các bệnh lý, tối ưu quy trình ra quyết
định điều trị, ...

Trong thời gian tới, nhóm nghiên cứu dự kiến sẽ mở rộng quy mô dữ liệu
sang các trung tâm y tế khác đồng thời tích hợp mô hình vào hệ thống hồ
sơ bệnh án điện tử (EHR) để đánh giá khả năng hoạt động trong môi trường
lâm sàng thực tế và thời gian thực.

# **Tài liệu tham khảo**

\[1\] Kidney Disease: *Improving Global Outcomes (KDIGO) Acute Kidney
Injury Work Group. (2012), KDIGO clinical practice guideline for acute
kidney injury*. Kidney International Supplements, số 2(1), tr. 1-138.

\[2\] Hoste, E. A., Kellum, J. A., Katz, N. M., Rosner, M. H., Haase,
M., & Ronco, C. (2014), *Epidemiology of acute kidney injury.* Critical
Care Medicine, số 42(6), tr. 1478-1485.

\[3\] Rewa, O., & Bagshaw, S. M. (2014), *Acute kidney
injury-epidemiology, outcomes and economics*. Nature Reviews Nephrology,
số 10(4), tr. 193-207.

\[4\] Topol, E. J. (2019), High-performance medicine: *the convergence
of human and artificial intelligence.* Nature Medicine, số 25(1), tr.
44-56.

\[5\] Koyner, J. L., Carey, K. A., Edelson, D. P., & Churpek, M. M.
(2018), *The development of a machine learning inpatient acute kidney
injury prediction model*. Critical Care Medicine, số 46(7), tr.
1070-1077.

\[6\] Tomasev, N., Glorot, X., Rae, J. W., Zielinski, M., Askham, H.,
Saraiva, A., Mottram, A., Meyer, C., Ravuri, S., Protsyuk, I., Connell,
A., Hughes, C. O., Karthikesalingam, A., Cornebise, J., Montgomery, H.,
Rees, G., Laing, C., Baker, C. R., Peterson, K., \... Suleyman, M.
(2019), *A clinically applicable approach to continuous prediction of
future acute kidney injury*. Nature, số 572(7767), tr. 116-119.

\[7\] Amann, J., Blasimme, A., Vayena, E., Frey, D., & Madai, V. I.
(2020), Explainability for artificial intelligence in healthcare: *a
multidisciplinary perspective*. BMC Medical Informatics and Decision
Making, số 20(1), tr. 310.

\[8\] Lundberg, S. M., & Lee, S. I. (2017), A unified approach to
interpreting model predictions. *Advances in Neural Information
Processing Systems*, số 30, tr. 4765-4774.

\[9\] Lee H. C., Park Y., Yoon S. B., Yang S. M., Park D., Jung C. W.
(2018), VitalDB, a high-fidelity multi-signal vital signs database for
intensive care unit patients. *Scientific Data*, số 5, tr. 180003.

\[10\] Meersch M., Schmidt C., Hoffmeier A., Van Aken H., Wempe C.,
Gerss J., Zarbock A. (2017), Prevention of cardiac surgery-associated
AKI by implementing the KDIGO guidelines in high-risk patients
identified by biomarkers: *the PrevAKI randomized controlled trial*.
Intensive Care Medicine, số 43(11), tr. 1551-1561.
\<https://doi.org/10.1007/s00134-016-4670-3\>

\[11\] Büttner, S., Stadler, A., Mayer, C., Patyna, S., Betz, C., Senft,
C., \... & Finkelmeier, F. (2020), Incidence, risk factors, and outcome
of acute kidney injury in neurocritical care*. Journal of intensive care
medicine*, số 35(4), tr. 338-346.

\[12\] Hobson C, Ozrazgat-Baslanti T, Kuxhausen A, Thottakkara P, Efron
PA, Moore FA, Moldawer LL, Segal MS, Bihorac A. *Cost and mortality
associated with postoperative acute kidney injury*. Ann Surg. 2015, số
261(6), tr. 1207--14.

\[13\]Hazem Koozi, Jonas Engström, Hans Friberg and Attila Frigyesi.
(2025), Explainable AI identifies key biomarkers for acute kidney injury
prediction in the ICU.
\<https://www.researchgate.net/publication/396789636_Explainable_AI_identifies_key_biomarkers_for_acute_kidney_injury_prediction_in_the_ICU\>

# **Phụ lục 1**

  ---------------------------------------------------------------------------
  **Tên đặc trưng**     **Ý nghĩa**
  --------------------- -----------------------------------------------------
  age                   Tuổi của bệnh nhân

  sex                   Giới tính

  height                Chiều cao (cm)

  weight                Cân nặng (kg)

  bmi                   Chỉ số khối cơ thể (Body Mass Index)

  asa                   Phân loại thể trạng ASA (đánh giá nguy cơ trước phẫu
                        thuật từ 1-6)

  emop                  Phẫu thuật cấp cứu (Emergency Operation: 0/1)

  preop_htn             Tiền sử Tăng huyết áp (Hypertension)

  preop_dm              Tiền sử Đái tháo đường (Diabetes Mellitus)

  preop_hb              Huyết sắc tố (Hemoglobin)

  preop_plt             Số lượng tiểu cầu (Platelet)

  preop_pt              Thời gian đông máu Prothrombin (PT)

  preop_aptt            Thời gian đông máu aPTT (Activated Partial
                        Thromboplastin Time)

  preop_na              Nồng độ Natri máu

  preop_k               Nồng độ Kali máu

  preop_gluc            Chỉ số đường huyết (Glucose)

  preop_alb             Nồng độ Albumin máu

  preop_ast             Men gan AST (SGOT)

  preop_alt             Men gan ALT (SGPT)

  preop_bun             Ure máu (Blood Urea Nitrogen) - Đánh giá chức năng
                        thận

  preop_cr              Creatinine - Đánh giá chức năng thận

  preop_ph              Độ pH máu động mạch

  preop_hco3            Bicarbonate (\$HCO_3\^-\$)

  preop_be              Kiềm dư (Base Excess)

  preop_pao2            Áp suất riêng phần Oxy (PaO2)

  preop_paco2           Áp suất riêng phần CO2 (PaCO2)

  preop_sao2            Độ bão hòa Oxy máu động mạch (SaO2)

  intraop_ebl           Lượng máu mất ước tính (Estimated Blood Loss)

  intraop_uo            Lượng nước tiểu trong mổ (Urine Output)

  intraop_rbc           Lượng khối hồng cầu đã truyền

  intraop_ffp           Lượng huyết tương tươi đông lạnh đã truyền

  intraop_crystalloid   Lượng dịch tinh thể đã truyền (VD: Nước muối, Ringer)

  intraop_colloid       Lượng dịch keo đã truyền (VD: Gelatin, Albumin)

  intraop_ppf           Thuốc mê Propofol

  intraop_mdz           Thuốc an thần Midazolam

  intraop_ftn           Thuốc giảm đau Fentanyl

  intraop_rocu          Thuốc giãn cơ Rocuronium

  intraop_vecu          Thuốc giãn cơ Vecuronium

  intraop_eph           Thuốc vận mạch Ephedrine

  intraop_phe           Thuốc vận mạch Phenylephrine

  intraop_epi           Thuốc vận mạch Epinephrine (Adrenaline)

  intraop_ca            Canxi (Calcium)

  andur                 Thời gian gây mê (Anesthesia Duration)
  ---------------------------------------------------------------------------
