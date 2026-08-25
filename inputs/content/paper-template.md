# Nhận diện cảm xúc tiếng Việt bằng mô hình Transformer nhẹ

**Nguyễn Văn An¹ `[20201234]`, Trần Minh Bình¹ `[20205678]`, Lê Thu Chi¹ `[20209012]`**

¹ Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, Đại học Kinh tế Quốc dân  
Email liên hệ: `an.nguyen@neu.edu.vn`

**Tóm tắt.** Nghiên cứu này đề xuất một mô hình Transformer nhẹ để phân loại cảm xúc trong văn bản tiếng Việt trên các thiết bị có tài nguyên hạn chế. Phương pháp kết hợp cơ chế chưng cất tri thức, rút gọn số lớp mã hóa và lượng tử hóa tham số nhằm giảm chi phí tính toán nhưng vẫn duy trì độ chính xác. Mô hình được đánh giá trên hai bộ dữ liệu bình luận sản phẩm và phản hồi dịch vụ, với ba nhãn cảm xúc: tích cực, trung lập và tiêu cực. Kết quả thực nghiệm cho thấy mô hình đề xuất giảm đáng kể số lượng tham số và thời gian suy luận so với mô hình Transformer cơ sở, đồng thời đạt điểm F1 cạnh tranh. Phân tích lỗi chỉ ra rằng các trường hợp mỉa mai, phủ định kép và câu chứa nhiều sắc thái cảm xúc vẫn là thách thức chính. Kết quả này cho thấy hướng tiếp cận có tiềm năng ứng dụng trong các hệ thống giám sát phản hồi khách hàng theo thời gian thực.

**Từ khóa:** phân tích cảm xúc · tiếng Việt · Transformer · chưng cất tri thức · mô hình nhẹ

## 1. Giới thiệu

Phân tích cảm xúc giúp doanh nghiệp và tổ chức hiểu thái độ của người dùng từ lượng lớn dữ liệu văn bản. Tuy nhiên, các mô hình ngôn ngữ hiện đại thường yêu cầu tài nguyên tính toán lớn, gây khó khăn khi triển khai trên thiết bị biên hoặc hệ thống có yêu cầu phản hồi nhanh.

Nghiên cứu này hướng tới ba mục tiêu: xây dựng mô hình gọn nhẹ cho tiếng Việt, duy trì chất lượng dự đoán gần với mô hình cơ sở, và đánh giá khả năng triển khai trong điều kiện tài nguyên hạn chế. Đóng góp chính gồm một quy trình nén mô hình nhiều giai đoạn, bộ thí nghiệm so sánh có kiểm soát và phân tích chi tiết các nhóm lỗi.

Phần còn lại của bài báo được tổ chức như sau: Mục 2 tổng quan nghiên cứu liên quan; Mục 3 trình bày phương pháp; Mục 4 mô tả thực nghiệm và kết quả; Mục 5 thảo luận; Mục 6 kết luận.

## 2. Công trình liên quan

### 2.1. Các phương pháp trước đây

Các nghiên cứu ban đầu thường sử dụng đặc trưng TF–IDF kết hợp với SVM hoặc hồi quy logistic. Gần đây, các kiến trúc Transformer và mô hình ngôn ngữ tiền huấn luyện đã cải thiện rõ rệt độ chính xác nhờ khả năng biểu diễn ngữ cảnh [2]. Một số công trình tiếp tục áp dụng chưng cất tri thức để chuyển thông tin từ mô hình giáo viên lớn sang mô hình học sinh nhỏ hơn [3].

### 2.2. Khoảng trống nghiên cứu

Phần lớn phương pháp hiện có tập trung vào tiếng Anh hoặc đánh giá trên phần cứng máy chủ. Việc kết hợp chưng cất, cắt giảm kiến trúc và lượng tử hóa cho văn bản tiếng Việt vẫn chưa được khảo sát đầy đủ, đặc biệt trong bối cảnh suy luận thời gian thực.

## 3. Phương pháp nghiên cứu

Phần này mô tả bài toán, kiến trúc đề xuất và quy trình huấn luyện để người đọc có thể tái lập thí nghiệm.

### 3.1. Phát biểu bài toán

Cho tập dữ liệu $D = \{(x_i, y_i)\}_{i=1}^{N}$, trong đó $x_i$ là một văn bản tiếng Việt và $y_i \in \{0,1,2\}$ lần lượt biểu diễn cảm xúc tiêu cực, trung lập và tích cực. Mục tiêu là học hàm phân loại $f_\theta$ sao cho:

$$
\hat{y}_i = \operatorname*{arg\,max}_{c} P_\theta(c \mid x_i). \tag{1}
$$

### 3.2. Phương pháp đề xuất

Quy trình gồm các bước chính:

1. Làm sạch văn bản, chuẩn hóa Unicode và tách từ.
2. Huấn luyện mô hình giáo viên trên toàn bộ tập huấn luyện.
3. Chưng cất tri thức sang mô hình học sinh có ít lớp mã hóa hơn.
4. Lượng tử hóa trọng số và hiệu chỉnh trên tập xác thực.
5. Đánh giá độ chính xác, tốc độ và mức sử dụng bộ nhớ.

Hình 1 minh họa luồng dữ liệu và quan hệ giữa mô hình giáo viên, mô hình học sinh và mô-đun lượng tử hóa.

![Sơ đồ kiến trúc của phương pháp đề xuất](path/to/figure-1.png)

*Hình 1. Tổng quan kiến trúc và quy trình của phương pháp đề xuất.*

### 3.3. Mô tả thuật toán

Ở mỗi lô dữ liệu, mô hình học sinh tối ưu đồng thời mất mát nhãn thật và mất mát chưng cất. Hệ số $\alpha$ kiểm soát mức đóng góp của hai thành phần; nhiệt độ $T$ làm mềm phân phối xác suất của mô hình giáo viên.

> **Định lý 1.** *Khi $\alpha \in [0,1]$, hàm mất mát kết hợp là một tổ hợp lồi của mất mát phân loại và mất mát chưng cất.*

> *Chứng minh.* Hai thành phần mất mát đều không âm. Vì các trọng số $\alpha$ và $1-\alpha$ không âm và có tổng bằng 1, hàm mục tiêu thỏa mãn định nghĩa của một tổ hợp lồi.

## 4. Thực nghiệm và kết quả

Phần này trình bày môi trường thực nghiệm, dữ liệu, kết quả định lượng và phân tích lỗi.

### 4.1. Thiết lập thực nghiệm

Thí nghiệm sử dụng:

- **Phần cứng:** 1 GPU 16 GB VRAM và CPU 8 lõi.
- **Phần mềm:** Python 3.11, PyTorch 2.x và Transformers 4.x.
- **Tham số:** batch size 32, learning rate $2\times10^{-5}$, 10 epoch.
- **Chỉ số đánh giá:** Accuracy, Macro-F1, thời gian suy luận và dung lượng mô hình.

### 4.2. Bộ dữ liệu

Mô hình được đánh giá trên hai bộ dữ liệu: bình luận thương mại điện tử và phản hồi dịch vụ. Mỗi bộ được chia thành tập huấn luyện, xác thực và kiểm thử theo tỷ lệ 80/10/10; phân bố nhãn được giữ gần tương đương giữa các tập.

### 4.3. Kết quả

Bảng 1 so sánh mô hình đề xuất với các đường cơ sở.

*Bảng 1. So sánh hiệu năng của các phương pháp.*

| Phương pháp | Accuracy | Macro-F1 |
|---|---:|---:|
| SVM + TF–IDF | 0,82 | 0,80 |
| Transformer cơ sở | **0,91** | **0,90** |
| Mô hình đề xuất | 0,90 | 0,89 |

### 4.4. Phân tích

Mô hình đề xuất chỉ giảm 0,01 điểm Macro-F1 so với Transformer cơ sở nhưng có kích thước nhỏ hơn và thời gian suy luận nhanh hơn. Sai số tập trung ở các câu mỉa mai, câu rất ngắn và câu chứa đồng thời nhận xét tích cực lẫn tiêu cực.

## 5. Thảo luận

Kết quả cho thấy chưng cất tri thức kết hợp lượng tử hóa là một lựa chọn phù hợp cho hệ thống phân tích cảm xúc cần độ trễ thấp. Dù vậy, thí nghiệm mới giới hạn ở văn bản ngắn và ba nhãn cảm xúc. Các đánh giá tiếp theo cần mở rộng sang dữ liệu đa miền, văn bản dài và thiết bị di động thực tế.

## 6. Kết luận

Bài báo đã trình bày một mô hình Transformer nhẹ cho bài toán phân tích cảm xúc tiếng Việt. Phương pháp duy trì chất lượng dự đoán gần với mô hình cơ sở trong khi giảm chi phí triển khai. Trong tương lai, nghiên cứu sẽ xem xét lượng tử hóa mức bit thấp hơn, học liên tục và khả năng xử lý tiếng lóng.

**Đóng góp của tác giả.** Nguyễn Văn An: hình thành ý tưởng, phương pháp, lập trình, viết bản thảo và trực quan hóa. Trần Minh Bình: phân tích, thực nghiệm, quản lý dữ liệu và hiệu đính. Lê Thu Chi: kiểm chứng, cung cấp nguồn lực, giám sát và hiệu đính.

## Tài liệu tham khảo

1. Author, A. B. “Contribution title.” *Proceedings of the 9th International Conference*, tr. 1–2. Publisher, 2010.
2. Author, F. “Article title.” *Journal Name*, 2(5), 99–110, 2016.
3. Author, F.; Author, S. “Title of a proceedings paper.” Trong *CONFERENCE 2016*, LNCS 9999, tr. 1–13. Springer, 2016. https://doi.org/10.10007/1234567890
4. Author, F.; Author, S.; Author, T. *Book Title*, ấn bản 2. Publisher, 1999.
5. LNCS Homepage. https://www.springer.com/lncs (truy cập ngày 25/10/2023).
