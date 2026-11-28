# Hồ sơ Dino ARK

Trang web tĩnh để xem và tính chỉ số, màu sắc của dino trong ARK: Survival Ascended (ASA) và ARK: Survival Evolved (ASE).

## Tính năng

- Tính chỉ số theo điểm hoang dã, đột biến và điểm cộng, với hệ số server Official hoặc Singleplayer.
- Nhập dino từ file `DinoExport .ini` của game (kéo thả file hoặc chọn cả thư mục `ShooterGame\Saved\DinoExports`), rồi tính ngược ra điểm.
- Nhập tay chỉ số đang thấy trong game để tính ngược điểm.
- Kho dino đã nhập: tìm kiếm, lọc theo loài và giới tính, xoá tất cả (có hoàn tác). Dữ liệu được lưu trên trình duyệt.
- Vùng màu: chọn bằng ô màu, ID màu hoặc tên màu. Hình dino được tô màu trực tiếp, kèm lệnh `cheat SetTargetDinoColor`.
- Xuất ảnh thẻ dino (PNG).
- Thông tin chi tiết từ ARK Wiki: hồ sơ, kỹ năng, chiến đấu, thuần hoá, công dụng, ghi chú.

## Chạy thử

Đây là trang tĩnh, chỉ cần một web server bất kỳ:

```
python -m http.server 8000
```

Sau đó mở http://localhost:8000.

Một số tính năng chỉ chạy khi mở trang như một Claude artifact: tải PNG qua `downloads`, tự nhập khi cài thành app trên máy tính (`desktop`), dịch tiếng Việt (`sample`). Khi mở ngoài Claude, các tính năng này tự ẩn hoặc báo không khả dụng.

## Cấu trúc

- `index.html`: toàn bộ giao diện và logic.
- `ase.json`, `asa.json`, `colors.json`: dữ liệu loài và màu.
- `img/*.json`: ảnh loài và mặt nạ màu (webp dạng data URL), chia theo chữ cái đầu.
- `wiki.json`, `wk/*.json`: dữ liệu tóm tắt và nội dung chi tiết từ ARK Wiki.
- `tools/`: script Python dùng để dựng các file dữ liệu trên.

## Nguồn dữ liệu và giấy phép

- Dữ liệu chỉ số, màu và ảnh loài lấy từ [ARK Smart Breeding (ARKStatsExtractor)](https://github.com/cadon/ARKStatsExtractor) của cadon (giấy phép MIT) và kho ảnh liên quan.
- Nội dung loài lấy từ [ARK Official Community Wiki](https://ark.wiki.gg), giấy phép CC BY-NC-SA 3.0.
- Dự án này không liên kết với Studio Wildcard. ARK là thương hiệu của Studio Wildcard.
