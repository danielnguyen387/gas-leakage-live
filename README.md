# Deploy GAS LEAKAGE DETECTION Live lên Render.com (Miễn phí, Link HTTPS cố định)

## 3 bước làm 1 lần duy nhất (mất ~2 phút):
1. Push thư mục dự án (có thư mục `cloud_relay/`) lên GitHub của bạn.
2. Vào **https://render.com** → đăng nhập bằng GitHub → bấm **New +** → **Web Service** → chọn repo của bạn:
   - **Root Directory**: `cloud_relay`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --workers 1 --threads 32 --timeout 0 --bind 0.0.0.0:$PORT server:app`
   - **Instance Type**: `Free`
   - Bấm **Create Web Service** và chờ ~1 phút để deploy xong.
3. Copy link cố định Render cấp (ví dụ: `https://gas-leakage-detection-live.onrender.com`), dán vào ô **Link Web Cloud** trong nút **`📡 Phát Web / QR`** của app rồi bấm **`▶ Phát lên Cloud`** là xong!

> **Mẹo ngày thi**: Mở link Web Cloud trước giờ trình bày ~1 phút để server Render Free thức dậy, sau đó để app chạy phát liên tục — link & mã QR cố định vĩnh viễn, có thể bấm **`💾 Lưu QR`** để in sẵn lên poster hoặc slide!
