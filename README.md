# 🏠 BDS Tool - Tìm kiếm Bất Động Sản Việt Nam

Tool dòng lệnh (CLI) giúp tìm kiếm, thu thập và phân tích dữ liệu bất động sản từ [batdongsan.com.vn](https://batdongsan.com.vn).

**Tính năng:**
- 🔍 Tìm kiếm BĐS theo tên dự án, đường, quận/huyện
- 💾 Tự động lưu kết quả vào database (SQLite)
- 📊 Phân tích biến động giá theo thời gian
- 📇 Trích xuất thông tin liên hệ (agent, SĐT)
- 📥 Xuất dữ liệu ra file CSV

---

## 📋 Mục lục

1. [Yêu cầu hệ thống](#-yêu-cầu-hệ-thống)
2. [Cài đặt từng bước](#-cài-đặt-từng-bước)
3. [Hướng dẫn sử dụng](#-hướng-dẫn-sử-dụng)
4. [Ví dụ thực tế](#-ví-dụ-thực-tế)
5. [Giải thích dữ liệu](#-giải-thích-dữ-liệu)
6. [Câu hỏi thường gặp](#-câu-hỏi-thường-gặp)
7. [Xử lý sự cố](#-xử-lý-sự-cố)

---

## 💻 Yêu cầu hệ thống

| Yêu cầu | Chi tiết |
|----------|----------|
| **Hệ điều hành** | macOS, Windows, Linux (có giao diện đồ họa) |
| **Python** | 3.9 trở lên |
| **Trình duyệt** | Chromium (tự động cài qua Playwright) |
| **Kết nối** | Internet ổn định |
| **Lưu ý quan trọng** | ⚠️ Phải chạy trên máy có **màn hình** (không chạy được trên server không giao diện) |

---

## 🔧 Cài đặt từng bước

### Bước 1: Mở Terminal

- **macOS**: Mở app `Terminal` (tìm trong Launchpad hoặc nhấn `Cmd + Space` → gõ "Terminal")
- **Windows**: Mở `PowerShell` hoặc `Command Prompt`

### Bước 2: Di chuyển vào thư mục project

```bash
cd /Users/macos/VScode/bds_tool
```

### Bước 3: Cài thư viện Python

```bash
pip3 install -r requirements.txt
```

Lệnh này sẽ cài các thư viện cần thiết:
- `playwright` – điều khiển trình duyệt tự động
- `beautifulsoup4` – đọc và phân tích HTML
- `click` – tạo giao diện dòng lệnh
- `rich` – hiển thị bảng đẹp trên terminal
- `pandas` – xử lý dữ liệu
- `pydantic` – kiểu dữ liệu

### Bước 4: Cài trình duyệt Chromium

```bash
playwright install chromium
```

> 💡 Chỉ cần chạy **một lần duy nhất**. Playwright sẽ tải và cài Chromium tự động.

### Bước 5: Xác nhận cài đặt thành công

```bash
python3 -m bds_tool --help
```

Nếu thành công, bạn sẽ thấy:

```
Usage: python -m bds_tool [OPTIONS] COMMAND [ARGS]...

  🏠 BDS Tool - Tìm kiếm bất động sản Việt Nam.

Commands:
  contacts  📇 Xem thông tin liên hệ agents/brokers.
  export    📥 Xuất dữ liệu ra file CSV.
  history   📊 Xem lịch sử biến động giá.
  search    🔍 Tìm kiếm bất động sản theo địa chỉ.
  stats     📈 Xem thống kê tổng quan.
```

✅ **Cài đặt hoàn tất!**

---

## 📖 Hướng dẫn sử dụng

### Quy tắc chung

Tất cả lệnh đều bắt đầu bằng:

```bash
python3 -m bds_tool <lệnh> <tham_số>
```

Xem hướng dẫn chi tiết cho từng lệnh bằng cách thêm `--help`:

```bash
python3 -m bds_tool search --help
```

---

### 1. 🔍 Lệnh `search` — Tìm kiếm bất động sản

Đây là lệnh chính. Tool sẽ mở trình duyệt, vào batdongsan.com.vn, tải dữ liệu, phân tích và lưu vào database.

#### Cú pháp

```bash
python3 -m bds_tool search "<tên dự án hoặc địa chỉ>" [tuỳ chọn]
```

#### Các tuỳ chọn

| Tuỳ chọn | Mặc định | Mô tả |
|----------|----------|-------|
| `--type` | `ban` | Loại giao dịch: `ban` (mua bán) hoặc `cho-thue` |
| `--category` | `can-ho` | Loại BĐS (xem bảng bên dưới) |
| `--pages` | `3` | Số trang kết quả cần tải (mỗi trang ~20 tin) |
| `--url` | — | Dùng URL batdongsan.com.vn trực tiếp (thay vì tự tạo) |
| `--no-save` | — | Không lưu vào database (chỉ xem) |

#### Danh sách `--category`

| Giá trị | Loại BĐS |
|---------|----------|
| `can-ho` | Căn hộ chung cư |
| `nha-rieng` | Nhà riêng |
| `nha-pho` | Nhà mặt phố |
| `nha-biet-thu` | Biệt thự, liền kề |
| `dat` | Đất |
| `dat-nen` | Đất nền dự án |
| `kho-xuong` | Kho, nhà xưởng |

#### Ví dụ

```bash
# Tìm căn hộ bán tại Haven Park (3 trang)
python3 -m bds_tool search "Haven Park" --pages 3

# Tìm nhà riêng bán tại Quận 7
python3 -m bds_tool search "Quận 7" --type ban --category nha-rieng

# Tìm căn hộ cho thuê tại Thủ Đức
python3 -m bds_tool search "Thủ Đức" --type cho-thue --category can-ho --pages 2

# Dùng URL trực tiếp (copy từ batdongsan.com.vn)
python3 -m bds_tool search "" --url "https://batdongsan.com.vn/ban-can-ho-chung-cu-quan-2" --pages 5
```

#### Chuyện gì xảy ra khi chạy `search`?

```
1. 🌐 Trình duyệt Chromium tự mở
2. ⏳ Truy cập batdongsan.com.vn (chờ bypass Cloudflare ~5-10 giây)
3. 📥 Tải từng trang kết quả (mỗi trang chờ vài giây)
4. 📄 Lưu HTML gốc vào data/html_cache/ (để debug)
5. 🔍 Phân tích HTML → trích xuất thông tin
6. 📊 Hiển thị bảng kết quả trên terminal
7. 💾 Lưu vào database SQLite (data/bds.db)
8. 🌐 Đóng trình duyệt
```

> ⚠️ **Quan trọng:** Trong quá trình tải, **KHÔNG đóng cửa sổ trình duyệt**. Hãy để tool tự chạy.

---

### 2. 📊 Lệnh `history` — Xem biến động giá

Sau khi đã `search` nhiều lần (ví dụ mỗi tuần search 1 lần), bạn có thể xem giá thay đổi thế nào theo thời gian.

```bash
python3 -m bds_tool history "Haven Park"
```

Kết quả hiển thị:
- Giá trung bình, thấp nhất, cao nhất theo từng ngày search
- So sánh giá theo số phòng ngủ (1PN, 2PN, 3PN)

> 💡 **Mẹo:** Search cùng một khu vực mỗi tuần để có dữ liệu biến động giá chính xác hơn.

---

### 3. 📇 Lệnh `contacts` — Xem thông tin liên hệ

Xem danh sách agents/brokers và số điện thoại (nếu có trong mô tả tin đăng).

```bash
# Xem contacts từ tất cả data đã thu thập
python3 -m bds_tool contacts

# Lọc theo khu vực cụ thể
python3 -m bds_tool contacts "Haven Park"
```

---

### 4. 📥 Lệnh `export` — Xuất dữ liệu ra CSV

Xuất dữ liệu đã thu thập ra file CSV để mở bằng Excel hoặc Google Sheets.

```bash
# Xuất tất cả
python3 -m bds_tool export

# Xuất theo khu vực + chỉ định tên file
python3 -m bds_tool export --address "Haven Park" -o haven_park.csv

# File sẽ được lưu tại thư mục hiện tại
```

Sau khi xuất, mở file CSV bằng:
- **Excel**: double-click file → chọn encoding UTF-8
- **Google Sheets**: Upload file lên Google Drive → Open with Google Sheets

---

### 5. 📈 Lệnh `stats` — Xem thống kê

Xem thống kê tổng quan về dữ liệu đã thu thập.

```bash
# Thống kê tất cả
python3 -m bds_tool stats

# Thống kê theo khu vực
python3 -m bds_tool stats "Haven Park"
```

Hiển thị:
- Tổng số tin đăng đã thu thập
- Tổng số lần search
- Giá trung bình / thấp nhất / cao nhất
- Giá trung bình trên mỗi m²
- Lịch sử search gần đây

---

## 🎯 Ví dụ thực tế

### Kịch bản 1: Khảo giá căn hộ tại Ecopark

```bash
# Bước 1: Tìm kiếm
python3 -m bds_tool search "Ecopark" --pages 5

# Bước 2: Xem thống kê
python3 -m bds_tool stats "Ecopark"

# Bước 3: Xem contacts để liên hệ
python3 -m bds_tool contacts "Ecopark"

# Bước 4: Xuất excel để phân tích thêm
python3 -m bds_tool export --address "Ecopark" -o ecopark_prices.csv
```

### Kịch bản 2: So sánh giá nhiều khu vực

```bash
# Search từng khu vực
python3 -m bds_tool search "Quận 2" --pages 3
python3 -m bds_tool search "Quận 7" --pages 3
python3 -m bds_tool search "Thủ Đức" --pages 3

# So sánh thống kê
python3 -m bds_tool stats "Quận 2"
python3 -m bds_tool stats "Quận 7"
python3 -m bds_tool stats "Thủ Đức"
```

### Kịch bản 3: Theo dõi biến động giá hàng tuần

```bash
# Tuần 1
python3 -m bds_tool search "Haven Park" --pages 3

# Tuần 2 (chạy lại cùng lệnh)
python3 -m bds_tool search "Haven Park" --pages 3

# Xem biến động
python3 -m bds_tool history "Haven Park"
```

---

## 📊 Giải thích dữ liệu

| Cột | Ý nghĩa | Ví dụ |
|-----|---------|-------|
| **Tiêu đề** | Tên tin đăng | "Bán căn hộ 2PN Haven Park" |
| **Giá** | Giá bán (tỷ VNĐ hoặc triệu VNĐ) | "3,05 tỷ", "850 triệu" |
| **DT** | Diện tích (m²) | "58 m²" |
| **Giá/m²** | Giá trên mỗi m² (triệu/m²) | "52,59 tr/m²" |
| **PN** | Số phòng ngủ | 2 |
| **Khu vực** | Xã/Phường, Quận/Huyện | "Xuân Quan, Văn Giang" |
| **Agent** | Tên người đăng (nếu có) | "Nguyễn Văn A" |
| **SĐT** | Số điện thoại trích từ mô tả | "0988123456" |

### Lưu ý về dữ liệu

- **"Giá thỏa thuận"** → Giá sẽ hiện `None`, không tính vào thống kê trung bình
- Một số tin đăng là **quảng cáo** (vay mua nhà, lãi suất) → Tool tự động lọc bỏ
- **SĐT** được trích tự động từ mô tả tin đăng, không phải lúc nào cũng có

---

## ❓ Câu hỏi thường gặp

### Q: Tại sao phải mở trình duyệt? Sao không chạy ngầm?

**A:** batdongsan.com.vn sử dụng Cloudflare để chặn bot. Trình duyệt phải mở ở chế độ GUI (có giao diện) thì mới vượt được Cloudflare. Nếu chạy ẩn (headless) sẽ bị chặn.

### Q: Mỗi lần search mất bao lâu?

**A:** Khoảng **30-60 giây cho mỗi trang**. Ví dụ `--pages 3` sẽ mất ~2-3 phút. Tool cố tình chờ giữa các trang để tránh bị block.

### Q: Dữ liệu lưu ở đâu?

**A:** 
- **Database:** `bds_tool/data/bds.db` (file SQLite)
- **HTML cache:** `bds_tool/data/html_cache/` (HTML gốc để debug)

### Q: Có thể xóa dữ liệu cũ không?

**A:** Xóa file database:
```bash
rm data/bds.db
```
Database sẽ tự tạo lại khi chạy search lần tiếp theo.

### Q: Làm sao dùng URL trực tiếp?

**A:** Vào batdongsan.com.vn bằng browser thường, tìm kiếm theo ý bạn, copy URL từ thanh địa chỉ, rồi dùng:
```bash
python3 -m bds_tool search "" --url "<URL đã copy>" --pages 3
```

---

## 🔧 Xử lý sự cố

### Lỗi: `No module named 'rich'` (hoặc thư viện khác)

```bash
pip3 install -r requirements.txt
```

### Lỗi: Playwright chưa cài Chromium

```bash
playwright install chromium
```

### Lỗi: Timeout / không tải được trang

- Kiểm tra kết nối internet
- Thử tăng thời gian chờ (timeout mặc định là 120 giây)
- Thử lại sau vài phút (có thể Cloudflare đang chặn tạm thời)

### Lỗi: Không tìm thấy tin đăng nào

- batdongsan.com.vn có thể đã thay đổi giao diện HTML → cần cập nhật selectors trong `parser.py`
- Kiểm tra file HTML cache (`data/html_cache/`) để xem HTML gốc

### Trình duyệt bị đơ / không đóng

- Nhấn `Ctrl+C` trong terminal để dừng tool
- Nếu vẫn không đóng, mở Activity Monitor (macOS) và kill tiến trình `Chromium`

---

## 📁 Cấu trúc thư mục

```
bds_tool/
├── README.md               ← File này
├── requirements.txt        ← Danh sách thư viện cần cài
├── data/
│   ├── bds.db              ← Database SQLite (tạo tự động)
│   └── html_cache/         ← HTML gốc đã tải (tạo tự động)
├── bds_tool/
│   ├── cli.py              ← Giao diện dòng lệnh
│   ├── scraper.py          ← Tải dữ liệu từ web
│   ├── parser.py           ← Phân tích HTML
│   ├── storage.py          ← Lưu/đọc database
│   ├── analyzer.py         ← Phân tích giá
│   ├── models.py           ← Cấu trúc dữ liệu
│   ├── url_builder.py      ← Tạo URL tìm kiếm
│   └── config.py           ← Cấu hình
└── tests/                  ← Bài kiểm tra tự động
```
