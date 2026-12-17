# Tuần 2: build, triển khai, kiểm thử chức năng (Việt)

Benchmark chính thức chuyển sang [Tuần 3](huong-dan-tuan-3.md).

## 0. Biến dùng chung và kiểm tra cấu hình tuần 1
Khai báo ở **mọi** terminal/SSH session trước khi chạy các lệnh bên dưới (máy cá nhân và cả hai EC2 đích):
```bash
REGION="us-east-1"
ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
REGISTRY="$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com"
REPO="$REGISTRY/arm-vs-x86-app"
```
Hai giá trị sau chỉ dùng ở máy cá nhân/CloudShell. Đây là giá trị ghi ở tuần 1, **phải kiểm tra** trước khi dùng:
```bash
SG_ID="sg-05d322b8d986b1a78"
BUCKET="arm-vs-x86-hoang-189674884472"
```
Kiểm tra với tài khoản Learner Lab đang dùng (mỗi phiên Learner Lab có thể cấp tài khoản mới, khi đó ECR, SG, S3 của tuần 1 có thể không còn):
```bash
echo "$ACCOUNT_ID"      # tuần 1 ghi: 189674884472; nếu khác, bucket và repo ECR phải tạo lại
aws ecr describe-repositories --region "$REGION" --repository-names arm-vs-x86-app \
  --query 'repositories[0].repositoryUri' --output text
aws ec2 describe-security-groups --region "$REGION" --group-ids "$SG_ID" \
  --query 'SecurityGroups[0].[GroupId,GroupName,VpcId]' --output text
aws s3api head-bucket --bucket "$BUCKET"
aws ec2 describe-instances --region "$REGION" --instance-ids <ID_x86> <ID_arm> \
  --query 'Reservations[].Instances[].[InstanceId,InstanceType,Placement.AvailabilityZone,SecurityGroups[0].GroupId]' \
  --output text    # 2 máy phải cùng AZ và cùng SG_ID
```
Nếu lệnh nào lỗi hoặc ID khác, cập nhật lại các biến trên theo cấu hình tuần 1 (hỏi Hoàng) trước khi chạy tiếp.

## 1. Test trên máy cá nhân, commit
```bash
docker build -t arm-vs-x86-app:local ./app
docker run --rm -p 8080:8080 arm-vs-x86-app:local
curl localhost:8080/health      # mở terminal khác
```
Nếu cần ghi kết quả job ra file, dùng đường dẫn ghi được cho user `nobody`:
```bash
docker run --rm arm-vs-x86-app:local python job.py --out /tmp/result.json
```

## 2. Build đa kiến trúc và push
Nạp credentials Learner Lab vào AWS CLI trước (không commit).
```bash
aws ecr get-login-password --region "$REGION" | docker login --username AWS --password-stdin "$REGISTRY"
docker run --privileged --rm tonistiigi/binfmt --install all
docker buildx inspect multiarch >/dev/null 2>&1 \
  || docker buildx create --name multiarch --driver docker-container
docker buildx use multiarch
docker buildx build --platform linux/amd64,linux/arm64 -t "$REPO:v1" --push ./app
docker buildx imagetools inspect "$REPO:v1"    # chụp ảnh: đủ linux/amd64 và linux/arm64
```
Dự phòng nếu QEMU lỗi hoặc quá chậm: build trên từng EC2 rồi gộp. Chép mã nguồn lên mỗi máy trước (`scp -r app ec2-user@<IP_public>:~/`), khai báo biến ở mục 0, rồi đăng nhập ECR và dùng `sudo` nhất quán cho mọi lệnh docker:
```bash
# Trên t3.small (x86_64)
sudo dnf install -y docker && sudo systemctl enable --now docker
aws ecr get-login-password --region "$REGION" | sudo docker login --username AWS --password-stdin "$REGISTRY"
sudo docker build -t "$REPO:v1-amd64" ./app && sudo docker push "$REPO:v1-amd64"

# Trên t4g.small (aarch64): làm tương tự
sudo dnf install -y docker && sudo systemctl enable --now docker
aws ecr get-login-password --region "$REGION" | sudo docker login --username AWS --password-stdin "$REGISTRY"
sudo docker build -t "$REPO:v1-arm64" ./app && sudo docker push "$REPO:v1-arm64"
```
Sau đó gộp manifest ở **máy cá nhân** (đã đăng nhập ECR ở bước trên, có sẵn buildx):
```bash
docker buildx imagetools create -t "$REPO:v1" "$REPO:v1-amd64" "$REPO:v1-arm64"
docker buildx imagetools inspect "$REPO:v1"
```

## 3. Chạy trên hai EC2 đích
Khai báo lại `REGION`, `ACCOUNT_ID`, `REGISTRY`, `REPO` (mục 0) trên từng EC2, rồi:
```bash
sudo dnf install -y docker && sudo systemctl enable --now docker
aws ecr get-login-password --region "$REGION" | sudo docker login --username AWS --password-stdin "$REGISTRY"
sudo docker run -d --name app \
  --restart unless-stopped \
  -p 8080:8080 \
  --cpus=2 \
  --memory=1g \
  "$REPO:v1"
curl localhost:8080/health      # x86_64 hoặc aarch64
```
Hai máy phải chạy cùng giới hạn CPU và RAM. Xác minh sau khi chạy:
```bash
sudo docker top app
sudo docker inspect app \
  --format 'NanoCPUs={{.HostConfig.NanoCpus}} Memory={{.HostConfig.Memory}}'
```
Kết quả dự kiến: `NanoCPUs=2000000000 Memory=1073741824`.

Kiểm tra hai máy cùng chế độ CPU credit (chạy ở CloudShell):
```bash
aws ec2 describe-instance-credit-specifications --instance-ids <ID_x86> <ID_arm>
```

## 4. Kiểm thử chức năng và tương thích
Chạy trên **từng** EC2 đích (Hoàng: t3.small, Việt: t4g.small):
```bash
uname -m                                   # x86_64 hoặc aarch64
sudo docker image inspect "$REPO:v1" --format '{{.Os}}/{{.Architecture}}'   # linux/amd64 hoặc linux/arm64
curl -s localhost:8080/health
curl -s "localhost:8080/hash?n=200000"
curl -s "localhost:8080/matrix?size=120"
sudo docker run --rm --cpus=2 --memory=1g "$REPO:v1" python job.py --rounds 2
sudo docker top app                        # 1 master + 2 worker Gunicorn
sudo docker logs --tail 50 app
```
`digest` và `checksum` phải giống nhau giữa hai máy. Thời gian chạy in ra ở bước này **không** dùng để so sánh hiệu năng.

Kiểm tra qua private IP (chạy từ máy đích còn lại hoặc một máy trong cùng VPC). Security group phải cho phép cổng 8080 từ chính nó, nhờ Hoàng kiểm tra:
```bash
curl -s --max-time 5 http://<IP_private_máy_đích>:8080/health
```

Kiểm tra container tự chạy lại: Stop rồi Start instance (Console hoặc CLI), SSH lại vào máy và chạy:
```bash
sudo docker ps --filter name=app
curl -s localhost:8080/health
```

CloudWatch: cùng Hoàng kiểm tra `CPUUtilization`, `NetworkIn`, `NetworkOut`, `StatusCheckFailed`, `CPUCreditBalance` của hai máy có dữ liệu.

Lỗi gặp phải (kể cả đã sửa) ghi vào [compatibility-issues](compatibility-issues.md); kết quả ghi vào [results-week2](results-week2.md).

## 5. Minh chứng, lưu S3, dọn dẹp
- Ảnh đặt trong `evidence/`, tên `YYYY-MM-DD_mo-ta.png`, phải thấy **Account ID, Region và thời gian**.
- Đẩy minh chứng và kết quả lên S3 (chạy ở máy cá nhân, tại thư mục gốc repo), rồi cùng Hoàng kiểm tra:
```bash
aws s3 cp evidence "s3://$BUCKET/week2/evidence/" --recursive
aws s3 cp docs/results-week2.md "s3://$BUCKET/week2/"
aws s3 ls "s3://$BUCKET/week2/" --recursive
```
- Commit, push GitHub, rồi stop hai máy:
```bash
aws ec2 stop-instances --region "$REGION" --instance-ids <ID_x86> <ID_arm>
```
