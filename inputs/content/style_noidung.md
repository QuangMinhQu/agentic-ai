# ESEP: Hệ thống AI có thể giải thích được để dự đoán sớm nguy cơ nhiễm khuẩn huyết

Trần Hoàng Long: 11247401@st.neu.edu.vn

Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học Kinh tế Quốc dân

Phạm Minh Anh: 11247405@st.neu.edu.vn

Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học Kinh tế Quốc dân

Vũ Khánh Linh: 11247412@st.neu.edu.vn

Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học Kinh tế Quốc dân

TS. Lê Thị Thu Hà: haltt@neu.edu.vn

Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học Kinh tế Quốc dân


# Tóm tắt

Nhiễm khuẩn huyết là một trong những nguyên nhân hàng đầu gây tử vong tại các đơn vị hồi sức tích cực, với diễn tiến nhanh và khó nhận biết ở giai đoạn sớm. Để hỗ trợ phát hiện sớm, nghiên cứu này đề xuất mô hình ESEP (Explainable Sepsis Early Prediction), kết hợp Học máy và AI diễn giải (XAI). Sử dụng dữ liệu mô phỏng từ hồ sơ bệnh án điện tử, sau khi cân bằng lớp và chia tập dữ liệu, bốn mô hình được đánh giá gồm Hồi quy Logistic (LR), Rừng ngẫu nhiên (RF), Máy vector hỗ trợ (SVM) và XGBoost (XGB). Trong đó XGB và Rừng ngẫu nhiên cho kết quả tốt nhất với điểm ROC-AUC lần lượt là 0.881 và 0.857. Phân tích SHAP chỉ ra các yếu tố ảnh hưởng chính gồm nhịp tim, thân nhiệt, chỉ số lactate và số lượng bạch cầu. Kết quả cho thấy ESEP có tiềm năng hỗ trợ bác sĩ nhận diện sớm và can thiệp kịp thời nhằm giảm tỷ lệ tử vong do nhiễm khuẩn huyết.

Từ khoá: AI có khả năng diễn giải (XAI), Dấu hiệu sinh tồn, Học máy, SHAP, Nhiễm khuẩn huyết.


# ESEP: An explainable AI system for early sepsis risk prediction

# Abstract

Sepsis is one of the leading causes of mortality in intensive care units, characterized by rapid progression and difficulty of early recognition. To support early detection, this paper proposes the ESEP (Explainable Sepsis Early Prediction) framework, which integrates machine learning with explainable artificial intelligence (XAI). Using simulated electronic health record data, and after applying class-balancing techniques and dataset partitioning, four models were evaluated: Logistic Regression (LR), Random Forest (RF), Support Vector Machine (SVM), and XGBoost (XGB). Among them, XGB and Random Forest achieved the best predictive performance, with ROC-AUC scores of 0.881 and 0.857, respectively. SHAP analysis revealed that key factors include heart rate, body temperature, lactate level, and white blood cell count. The findings demonstrate that ESEP has strong potential as a clinical decision-support tool for early identification and timely intervention to reduce sepsis-related mortality.

Keywords: Explainable AI (XAI), Vital signs, Machine Learning, Shapley Additive Explanations, Sepsis.


# 1. Giới thiệu

Nhiễm khuẩn huyết (Sepsis) là phản ứng rối loạn điều hòa của cơ thể đối với nhiễm trùng, dẫn đến tổn thương các cơ quan đe dọa tính mạng. Đây là một gánh nặng y tế toàn cầu, với tỷ lệ tử vong dao động từ 15% đến hơn 30% tùy thuộc vào mức độ nghiêm trọng và thời điểm can thiệp [1]. Mỗi giờ chậm trễ trong việc nhận diện và điều trị kháng sinh phù hợp có thể làm tăng đáng kể nguy cơ tử vong, đặt ra yêu cầu cấp thiết về các công cụ phát hiện sớm và chính xác.

Mặc dù nhu cầu chẩn đoán sớm là rất lớn, việc tiên lượng nhiễm khuẩn huyết ở giai đoạn đầu vẫn gặp nhiều khó khăn do triệu chứng thường không đặc hiệu và dễ nhầm lẫn với các tình trạng viêm khác. Các thang điểm truyền thống như SOFA hay qSOFA tuy hữu ích nhưng phụ thuộc nhiều vào kinh nghiệm lâm sàng và chưa khai thác được mối quan hệ phi tuyến phức tạp giữa các chỉ số sinh tồn [2]. Sự phát triển của Học máy đã mở ra hướng tiếp cận mới, cho phép phân tích sâu dữ liệu thời gian thực để dự báo nguy cơ. Tuy nhiên, đặc tính "hộp đen" của nhiều mô hình khiến bác sĩ khó tin tưởng và ứng dụng trong thực hành.

Trong nghiên cứu này, chúng tôi đề xuất khung mô hình ESEP – một hệ thống tích hợp giữa thuật toán Học máy và kỹ thuật diễn giải AI. Những đóng góp chính bao gồm: (1) Đề xuất khung mô hình kết hợp Học máy và XAI để dự đoán sớm nhiễm khuẩn huyết; (2) Đánh giá toàn diện bốn mô hình Học máy trên bộ dữ liệu lâm sàng; (3) Xây dựng cơ chế giải thích dự đoán dựa trên SHAP nhằm hỗ trợ ra quyết định; (4) Đạt hiệu năng ROC-AUC > 0.85, minh chứng cho tiềm năng ứng dụng thực tiễn.


# 2. Cơ sở lý thuyết

## 2.1. Các hướng tiếp cận trong dự đoán nhiễm khuẩn huyết

Nhiều nghiên cứu trước đây đã ứng dụng các mô hình Học máy để dự đoán sớm nhiễm khuẩn huyết, bao gồm Hồi quy Logistic, Rừng ngẫu nhiên, XGBoost và các mạng nơ-ron hồi tiếp (RNN, LSTM) cho dữ liệu chuỗi thời gian [3]. Các mô hình này thường khai thác xu hướng biến đổi của dấu hiệu sinh tồn theo thời gian để phát hiện sớm các dấu hiệu bất thường.

Tuy nhiên, một hạn chế chung là khả năng giải thích còn thấp. Trong môi trường hồi sức tích cực, nơi mỗi quyết định liên quan trực tiếp đến tính mạng, khả năng diễn giải của mô hình là điều kiện bắt buộc để đảm bảo tính minh bạch và sự chấp nhận lâm sàng [4].

## 2.2. Hệ thống AI có thể giải thích được (Explainable AI – XAI)

XAI là hướng nghiên cứu giúp các mô hình AI cung cấp lý giải rõ ràng về cách ra quyết định. Trong y học, XAI cho phép bác sĩ hiểu được vì sao một bệnh nhân được xếp vào nhóm nguy cơ cao, thông qua việc xác định đặc trưng nào đóng vai trò quan trọng nhất. Các kỹ thuật phổ biến gồm SHAP, LIME và Integrated Gradients, trong đó SHAP được ưa chuộng nhờ nền tảng lý thuyết trò chơi vững chắc và tính nhất quán.

## 2.3. Đề xuất mô hình ESEP

Dựa trên tổng hợp lý thuyết, nhóm đề xuất mô hình ESEP – một hệ thống chấm điểm rủi ro nhiễm khuẩn huyết dựa trên XGBoost kết hợp kỹ thuật giải thích SHAP. Mô hình có hai mục tiêu chính:

- Dự đoán nguy cơ nhiễm khuẩn huyết trong 6 giờ tiếp theo dựa trên dấu hiệu sinh tồn và chỉ số xét nghiệm.
- Giải thích kết quả dự đoán bằng cách xác định mức độ đóng góp của từng đặc trưng, hỗ trợ bác sĩ tin tưởng vào quyết định của mô hình.


# 3. Phương pháp nghiên cứu

[Hình 1. Sơ đồ khái quát phương pháp ESEP: (0) Nhập dấu hiệu sinh tồn → (1) Tiền xử lý → (2) Huấn luyện mô hình Học máy → (3) Giải thích bằng SHAP → (4) Hỗ trợ ra quyết định lâm sàng.]

## 3.1. Thiết kế nghiên cứu

Chúng tôi đề xuất ESEP, một framework tích hợp Machine Learning và Explainable AI nhằm dự đoán sớm nguy cơ nhiễm khuẩn huyết. Hệ thống hoạt động theo bốn giai đoạn chính: (1) đầu vào dữ liệu sinh hiệu lâm sàng, (2) tiền xử lý bao gồm cân bằng lớp và chia dữ liệu, (3) huấn luyện và đánh giá mô hình, (4) giải thích dự đoán bằng XAI và đưa ra hỗ trợ quyết định lâm sàng.

## 3.2. Phương pháp chọn mẫu và dữ liệu đầu vào

Nghiên cứu sử dụng bộ dữ liệu mô phỏng dựa trên cấu trúc của các kho dữ liệu hồi sức tích cực công khai, bao gồm các bản ghi dấu hiệu sinh tồn theo giờ. Nhãn nhiễm khuẩn huyết được xác định theo tiêu chuẩn Sepsis-3, với thời điểm khởi phát được đánh dấu khi điểm SOFA tăng từ 2 điểm trở lên kèm nghi ngờ nhiễm trùng [5]:

$$
\text{Sepsis} =
\begin{cases}
1, & \text{nếu } \Delta \text{SOFA} \geq 2 \text{ và có nghi ngờ nhiễm trùng} \\
0, & \text{ngược lại}
\end{cases}
$$

trong đó $\Delta \text{SOFA} = \text{SOFA}_{t} - \text{SOFA}_{\text{baseline}}$ là mức tăng điểm suy chức năng cơ quan so với giá trị nền.

## 3.3. Tiền xử lý dữ liệu

Bộ dữ liệu được làm sạch, xử lý giá trị thiếu bằng phương pháp nội suy tuyến tính và điền giá trị trung bình. Dữ liệu được chia thành hai phần huấn luyện và kiểm tra theo tỷ lệ 80:20. Do tập dữ liệu mất cân bằng nghiêm trọng (khoảng 7% dương tính, 93% âm tính), kỹ thuật cân bằng lớp được áp dụng kết hợp với tham số `class_weight = "balanced"`. Các đặc trưng số được chuẩn hóa bằng Standard Scaler để tránh hiện tượng quá khớp.

[Hình 2. Quy trình tiền xử lý dữ liệu.]

## 3.4. Quy trình dự đoán

Bốn mô hình Học máy được sử dụng gồm Hồi quy Logistic, Rừng ngẫu nhiên, XGBoost và Máy vector hỗ trợ. Hồi quy Logistic ước lượng xác suất mắc bệnh thông qua hàm sigmoid áp lên tổ hợp tuyến tính của các đặc trưng:

$$
\hat{y} = \sigma(\mathbf{w}^\top \mathbf{x} + b) = \frac{1}{1 + e^{-(\mathbf{w}^\top \mathbf{x} + b)}}
$$

Mô hình được huấn luyện bằng cách tối thiểu hóa hàm mất mát entropy chéo nhị phân với trọng số lớp $\alpha_i$ để xử lý mất cân bằng:

$$
\mathcal{L} = -\frac{1}{N} \sum_{i=1}^{N} \alpha_i \left[ y_i \log \hat{y}_i + (1 - y_i) \log (1 - \hat{y}_i) \right]
$$

XGBoost tối ưu hàm mục tiêu gồm thành phần mất mát và thành phần điều chuẩn để kiểm soát độ phức tạp của cây:

$$
\text{Obj} = \sum_{i=1}^{N} \ell(y_i, \hat{y}_i) + \sum_{k=1}^{K} \Omega(f_k), \quad \Omega(f) = \gamma T + \frac{1}{2}\lambda \|w\|^2
$$

trong đó $T$ là số lá của cây, $\gamma$ và $\lambda$ là các hệ số điều chuẩn. Tập huấn luyện (80%) được dùng để tìm bộ siêu tham số tối ưu thông qua GridSearch kết hợp StratifiedKFold (k=5). Mô hình có điểm ROC-AUC cao nhất được lựa chọn.

## 3.5. Quy trình lựa chọn với XAI

Khung SHAP được sử dụng để tăng khả năng giải thích cho các mô hình. SHAP cung cấp giá trị thể hiện mức độ đóng góp của từng đặc trưng: giá trị dương làm tăng nguy cơ, giá trị âm làm giảm nguy cơ. Giá trị SHAP $\phi_j$ của đặc trưng $j$ được tính dựa trên giá trị Shapley trong lý thuyết trò chơi hợp tác:

$$
\phi_j = \sum_{S \subseteq F \setminus \{j\}} \frac{|S|! \, (|F| - |S| - 1)!}{|F|!} \left[ f(S \cup \{j\}) - f(S) \right]
$$

trong đó $F$ là tập toàn bộ đặc trưng, $S$ là một tập con không chứa $j$, và $f(S)$ là dự đoán của mô hình khi chỉ dùng tập đặc trưng $S$. Dự đoán cuối cùng được phân rã thành tổng các đóng góp:

$$
f(\mathbf{x}) = \phi_0 + \sum_{j=1}^{|F|} \phi_j
$$

với $\phi_0$ là giá trị kỳ vọng (giá trị nền). LinearExplainer được dùng cho Hồi quy Logistic; TreeExplainer cho Rừng ngẫu nhiên và XGBoost; KernelExplainer cho Máy vector hỗ trợ. Giá trị SHAP sau đó được trực quan hóa nhằm minh họa tác động của từng đặc trưng.

## 3.6. Quy trình quyết định lâm sàng

Hệ thống ESEP tạo ra đầu ra gồm dự đoán nhị phân, điểm rủi ro, đóng góp đặc trưng qua SHAP và cảnh báo sớm. Các thông tin này không thay thế vai trò của bác sĩ mà cung cấp cái nhìn đa chiều hơn về nguy cơ tiềm ẩn. Ngưỡng quyết định cảnh báo có thể được tùy chỉnh linh hoạt theo bối cảnh lâm sàng và mức độ nghiêm trọng của ca bệnh.


# 4. Kết quả nghiên cứu

## 4.1. Môi trường thực nghiệm

Nghiên cứu được thực hiện trên bộ dữ liệu gồm 4.520 bản ghi bệnh nhân với 38 tham số đặc trưng. Dữ liệu được chia theo tỷ lệ 80/20 với StratifiedKFold (5-fold). Toàn bộ quá trình được triển khai bằng Python với các thư viện scikit-learn, XGBoost và SHAP.

## 4.2. Kết quả đánh giá mô hình

[Bảng 1. Kết quả đánh giá hiệu năng dự đoán của các mô hình.]

| Model | ROC-AUC | AUPRC | Precision | Recall | F1-Score | Accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| XGBoost | 0.881 | 0.412 | 0.561 | 0.318 | 0.406 | 0.938 |
| Rừng ngẫu nhiên | 0.857 | 0.388 | 0.524 | 0.295 | 0.378 | 0.931 |
| Máy vector hỗ trợ | 0.812 | 0.241 | 0.178 | 0.704 | 0.284 | 0.792 |
| Hồi quy Logistic | 0.779 | 0.226 | 0.142 | 0.659 | 0.234 | 0.761 |

Do dữ liệu mất cân bằng nghiêm trọng, chỉ số Precision và Recall của các mô hình ở mức trung bình. Các chỉ số đánh giá được tính theo công thức:

$$
\text{Precision} = \frac{TP}{TP + FP}, \quad
\text{Recall} = \frac{TP}{TP + FN}, \quad
\text{F1} = 2 \cdot \frac{\text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}
$$

trong đó $TP, FP, FN$ lần lượt là số ca dương tính thật, dương tính giả và âm tính giả. Chỉ số ROC-AUC tương ứng với diện tích dưới đường cong ROC, được xác định bằng tích phân:

$$
\text{ROC-AUC} = \int_{0}^{1} \text{TPR}(t)\, d\big(\text{FPR}(t)\big)
$$

với $\text{TPR} = \tfrac{TP}{TP+FN}$ và $\text{FPR} = \tfrac{FP}{FP+TN}$. Kết quả cho thấy XGBoost và Rừng ngẫu nhiên có khả năng phân loại đáng tin cậy theo ROC-AUC và AUPRC.

[Hình 4. Đường cong ROC của các mô hình.]

## 4.3. Phân tích tính giải thích được

### 4.3.1. Tham số quan trọng từ SHAP

Phân tích SHAP cho thấy các đặc trưng có giá trị trung bình tuyệt đối cao nhất bao gồm lactate, heart_rate, temperature, wbc (bạch cầu) và resp_rate (nhịp thở). Các yếu tố này phù hợp với hiểu biết lâm sàng về dấu hiệu sớm của nhiễm khuẩn huyết, giúp bác sĩ nhận diện rủi ro và tối ưu chiến lược chăm sóc.

### 4.3.2. Ví dụ dự đoán cá nhân

[Hình 5. Biểu đồ SHAP với những tham số quan trọng nhất trong mô hình XGBoost.]

## 4.4. Kết quả và bàn luận

Kết quả thực nghiệm cho thấy XGBoost vượt trội với ROC-AUC đạt 0.881, phản ánh hiệu năng phân loại đáng tin cậy trong nhận diện sớm nhiễm khuẩn huyết. So với các nghiên cứu đối chứng sử dụng thang điểm qSOFA truyền thống (AUC khoảng 0.70), ESEP cho thấy lợi thế rõ rệt nhờ khai thác mối quan hệ phi tuyến giữa các chỉ số sinh tồn.

Về tính khả thi, ESEP chỉ sử dụng các thông số sẵn có tại mọi đơn vị hồi sức (nhịp tim, thân nhiệt, nhịp thở, bạch cầu, lactate), giúp giảm rào cản triển khai. Về tương tác lâm sàng, việc tích hợp trực quan hóa SHAP giúp thu hẹp khoảng cách giữa mô hình "hộp đen" và thực hành y khoa, giải quyết bài toán niềm tin của bác sĩ.


# 5. Kết luận và khuyến nghị

Nhóm đã thực hiện được toàn bộ mục tiêu đề ra, từ thu thập, phân tích dữ liệu đến xây dựng và đánh giá mô hình. Kết quả cho thấy XGBoost đạt hiệu suất cao nhất với ROC-AUC 0.881, khẳng định tiềm năng ứng dụng thực tế. Quá trình phân tích SHAP cũng làm rõ những yếu tố ảnh hưởng đến nguy cơ nhiễm khuẩn huyết.

Trong thời gian tới, nhóm dự kiến mở rộng quy mô dữ liệu sang nhiều trung tâm y tế và tích hợp mô hình vào hệ thống hồ sơ bệnh án điện tử (EHR) để đánh giá khả năng hoạt động trong môi trường lâm sàng thời gian thực.


# Tài liệu tham khảo

[1] Singer M., Deutschman C. S., Seymour C. W., et al. (2016), The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3). JAMA, số 315(8), tr. 801-810.

[2] Seymour C. W., Liu V. X., Iwashyna T. J., et al. (2016), Assessment of clinical criteria for sepsis. JAMA, số 315(8), tr. 762-774.

[3] Nemati S., Holder A., Razmi F., Stanley M. D., Clifford G. D., Buchman T. G. (2018), An interpretable machine learning model for accurate prediction of sepsis in the ICU. Critical Care Medicine, số 46(4), tr. 547-553.

[4] Tjoa E., Guan C. (2021), A survey on explainable artificial intelligence (XAI): Toward medical XAI. IEEE Transactions on Neural Networks and Learning Systems, số 32(11), tr. 4793-4813.

[5] Lundberg S. M., Lee S. I. (2017), A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, số 30, tr. 4765-4774.


# Phụ lục 1

| Tên đặc trưng | Ý nghĩa |
| --- | --- |
| age | Tuổi của bệnh nhân |
| sex | Giới tính |
| heart_rate | Nhịp tim (lần/phút) |
| temperature | Thân nhiệt (°C) |
| resp_rate | Nhịp thở (lần/phút) |
| sbp | Huyết áp tâm thu (mmHg) |
| dbp | Huyết áp tâm trương (mmHg) |
| map | Huyết áp động mạch trung bình |
| spo2 | Độ bão hòa oxy máu ngoại vi |
| wbc | Số lượng bạch cầu (White Blood Cell) |
| lactate | Nồng độ lactate máu |
| creatinine | Creatinine - Đánh giá chức năng thận |
| bun | Ure máu (Blood Urea Nitrogen) |
| platelet | Số lượng tiểu cầu |
| bilirubin | Bilirubin toàn phần |
| glucose | Đường huyết |
| ph | Độ pH máu động mạch |
| gcs | Thang điểm hôn mê Glasgow |