#!/usr/bin/env bash
# infra/setup.sh - Kiểm tra và dựng nền tảng AWS cho arm-vs-x86 (Learner Lab)
#
# Chạy trong AWS CloudShell sau khi khởi động Learner Lab và nạp credentials.
# Không lưu credentials, IP cá nhân hoặc secret vào repository.
#
# Các lệnh:
#   ./infra/setup.sh check       # kiểm tra danh tính, VPC, subnet, route, IAM
#   ./infra/setup.sh verify      # xác minh SG, S3, ECR và tags hiện có
#   HOANG_IP=x.x.x.x VIET_IP=y.y.y.y ./infra/setup.sh sg
#   BUCKET=arm-vs-x86-hoang-189674884472 ./infra/setup.sh s3
#   ./infra/setup.sh ecr
#
# LƯU Ý:
# - Các lệnh sg/s3/ecr chỉ tạo nếu chưa thấy tài nguyên tương ứng.
# - Script không xóa tài nguyên. Kiểm tra kỹ trước khi chạy trong Learner Lab.
# - S3 bucket name phải duy nhất toàn cầu.
# - Owner mặc định là Hoang; có thể đặt OWNER=Viet khi cần.

set -euo pipefail

REGION="us-east-1"
PROJECT="arm-vs-x86"
OWNER="${OWNER:-Hoang}"
SG_NAME="${PROJECT}-sg"
SG_ID="${SG_ID:-sg-05d322b8d986b1a78}"
VPC_ID="${VPC_ID:-vpc-05775a3e7f2a22950}"
BUCKET="${BUCKET:-arm-vs-x86-hoang-189674884472}"
REPO="${PROJECT}-app"

export AWS_DEFAULT_REGION="$REGION"

ACCOUNT="$(aws sts get-caller-identity --query Account --output text)"
banner() { printf '%s | Account: %s | Region: %s\n' "$(date '+%F %T %Z')" "$ACCOUNT" "$REGION"; }

check() {
  banner
  aws sts get-caller-identity

  echo "--- Default VPC ---"
  aws ec2 describe-vpcs --filters Name=vpc-id,Values="$VPC_ID" \
    --query 'Vpcs[].{VpcId:VpcId,CIDR:CidrBlock,Default:IsDefault}' --output table

  echo "--- Subnet / AZ ---"
  aws ec2 describe-subnets --filters Name=vpc-id,Values="$VPC_ID" \
    --query 'Subnets[].{AZ:AvailabilityZone,Subnet:SubnetId,CIDR:CidrBlock,PublicIP:MapPublicIpOnLaunch}' \
    --output table

  echo "--- Internet Gateway ---"
  aws ec2 describe-internet-gateways \
    --filters Name=attachment.vpc-id,Values="$VPC_ID" \
    --query 'InternetGateways[].InternetGatewayId' --output text

  echo "--- Route table ---"
  aws ec2 describe-route-tables --filters Name=vpc-id,Values="$VPC_ID" \
    --query 'RouteTables[].{RouteTableId:RouteTableId,Routes:Routes[].{Dest:DestinationCidrBlock,Target:GatewayId}}' \
    --output json

  echo "--- LabRole / LabInstanceProfile ---"
  aws iam get-role --role-name LabRole \
    --query 'Role.{Name:RoleName,Arn:Arn}' --output table
  aws iam get-instance-profile --instance-profile-name LabInstanceProfile \
    --query 'InstanceProfile.{Name:InstanceProfileName,Roles:Roles[].RoleName}' --output json
}

verify() {
  banner
  echo "--- Security Group ---"
  aws ec2 describe-security-groups --group-ids "$SG_ID" \
    --query 'SecurityGroups[0].{GroupId:GroupId,Name:GroupName,VpcId:VpcId,Tags:Tags,Ingress:IpPermissions[].{Protocol:IpProtocol,From:FromPort,To:ToPort,CIDR:IpRanges[].CidrIp}}' \
    --output json

  echo "--- S3 public access block and tags ---"
  aws s3api get-public-access-block --bucket "$BUCKET"
  aws s3api get-bucket-tagging --bucket "$BUCKET"

  echo "--- ECR repository ---"
  aws ecr describe-repositories --repository-names "$REPO" \
    --query 'repositories[0].{Name:repositoryName,URI:repositoryUri,ScanOnPush:imageScanningConfiguration.scanOnPush}' \
    --output table
  aws ecr get-login-password --region "$REGION" >/dev/null
  echo "ECR token OK (token not displayed)"
}

sg() {
  : "${HOANG_IP:?Set HOANG_IP to Hoang public IPv4 without /32}"
  : "${VIET_IP:?Set VIET_IP to Viet public IPv4 without /32}"
  banner

  EXISTING="$(aws ec2 describe-security-groups \
    --filters Name=group-name,Values="$SG_NAME" Name=vpc-id,Values="$VPC_ID" \
    --query 'SecurityGroups[0].GroupId' --output text)"
  if [[ "$EXISTING" != "None" && -n "$EXISTING" ]]; then
    echo "Security Group already exists: $EXISTING"
    echo "No duplicate SG or ingress rules were created."
    return
  fi

  NEW_SG="$(aws ec2 create-security-group \
    --group-name "$SG_NAME" \
    --description "Security Group for ${PROJECT}" \
    --vpc-id "$VPC_ID" \
    --tag-specifications "ResourceType=security-group,Tags=[{Key=Project,Value=${PROJECT}},{Key=Owner,Value=${OWNER}},{Key=Name,Value=${SG_NAME}}]" \
    --query GroupId --output text)"
  echo "Created Security Group: $NEW_SG"

  for ENTRY in "Hoang:${HOANG_IP}" "Viet:${VIET_IP}"; do
    NAME="${ENTRY%%:*}"
    IP="${ENTRY#*:}"
    aws ec2 authorize-security-group-ingress --group-id "$NEW_SG" --ip-permissions \
      "IpProtocol=tcp,FromPort=22,ToPort=22,IpRanges=[{CidrIp=${IP}/32,Description=${NAME}-ssh}]" \
      "IpProtocol=tcp,FromPort=8080,ToPort=8080,IpRanges=[{CidrIp=${IP}/32,Description=${NAME}-app}]"
  done
  aws ec2 describe-security-groups --group-ids "$NEW_SG" \
    --query 'SecurityGroups[0].IpPermissions' --output json
  echo "Security check: verify no ingress source is 0.0.0.0/0."
}

s3() {
  banner
  if aws s3api head-bucket --bucket "$BUCKET" 2>/dev/null; then
    echo "Bucket already exists and is accessible: $BUCKET"
    echo "Skipping create to avoid BucketAlreadyExists/BucketAlreadyOwnedByYou."
  else
    aws s3api create-bucket --bucket "$BUCKET" --region "$REGION"
  fi

  aws s3api put-public-access-block --bucket "$BUCKET" \
    --public-access-block-configuration \
    BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
  aws s3api put-bucket-tagging --bucket "$BUCKET" \
    --tagging "TagSet=[{Key=Project,Value=${PROJECT}},{Key=Owner,Value=${OWNER}}]"
  aws s3api get-public-access-block --bucket "$BUCKET"
  aws s3api get-bucket-tagging --bucket "$BUCKET"
}

ecr() {
  banner
  if aws ecr describe-repositories --repository-names "$REPO" >/dev/null 2>&1; then
    echo "ECR repository already exists: $REPO; skipping create."
  else
    aws ecr create-repository --repository-name "$REPO" \
      --image-scanning-configuration scanOnPush=true \
      --tags Key=Project,Value="$PROJECT" Key=Owner,Value="$OWNER"
  fi
  aws ecr describe-repositories --repository-names "$REPO" \
    --query 'repositories[0].repositoryUri' --output text
  aws ecr get-login-password --region "$REGION" >/dev/null
  echo "ECR token OK (token not displayed)"
}

case "${1:-}" in
  check)  check ;;
  verify) verify ;;
  sg)     sg ;;
  s3)     s3 ;;
  ecr)    ecr ;;
  *)
    echo "Usage: $0 {check|verify|sg|s3|ecr}"
    exit 1
    ;;
esac
