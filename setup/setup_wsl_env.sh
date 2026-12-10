#!/usr/bin/env bash
# setup_wsl_env.sh - Ubuntu(WSL2) 실습 개발 환경 자동 설정 (여러 번 실행해도 안전하게 동작)
# 사용법: bash setup_wsl_env.sh
set -euo pipefail

info()  { printf '\033[1;34m[INFO]\033[0m %s\n' "$*"; }
ok()    { printf '\033[1;32m[ OK ]\033[0m %s\n' "$*"; }
warn()  { printf '\033[1;33m[WARN]\033[0m %s\n' "$*"; }

echo "=== Ubuntu WSL Development Environment Auto-Setup ==="

# 0. WSL 여부 확인
if grep -qi microsoft /proc/version 2>/dev/null; then ok "WSL 환경 확인"; else warn "WSL이 아닌 환경입니다. 계속 진행합니다."; fi

# 1. 시스템 업데이트
info "패키지 목록 업데이트 및 보안 업데이트"
sudo apt update && sudo apt upgrade -y

# 2. 필수 패키지: 이미 설치된 것은 건너뜀 (dpkg -s 로 확인)
PKGS=(build-essential curl wget git unzip ca-certificates gnupg lsb-release vim tmux python3-pip python3-venv)
MISSING=()
for p in "${PKGS[@]}"; do
  if dpkg -s "$p" >/dev/null 2>&1; then ok "$p 설치됨"; else MISSING+=("$p"); fi
done
if ((${#MISSING[@]})); then
  info "설치: ${MISSING[*]}"
  sudo apt install -y "${MISSING[@]}"
fi

# 3. uv 설치 (없을 때만)
if command -v uv >/dev/null 2>&1; then
  ok "uv $(uv --version | awk '{print $2}') 설치됨"
else
  info "uv 설치"
  curl -LsSf https://astral.sh/uv/install.sh | sh
  # shellcheck disable=SC1091
  source "$HOME/.local/bin/env"
fi
uv python install 3.12 && ok "Python 3.12 (uv) 준비"

# 4. 프로젝트 폴더
mkdir -p "$HOME/prj" && ok "프로젝트 폴더 $HOME/prj"

# 5. Git 설정: 비어 있을 때만 안내
if [[ -z "$(git config --global user.name || true)" ]]; then
  warn "git 사용자 정보가 없습니다. 다음을 실행하세요:"
  echo "    git config --global user.name  '이름'"
  echo "    git config --global user.email '학교메일@ac.kr'"
else
  ok "git user: $(git config --global user.name) <$(git config --global user.email)>"
fi
git config --global init.defaultBranch main

# 6. GitHub SSH 키 (없을 때만 생성)
if [[ -f "$HOME/.ssh/id_ed25519.pub" ]]; then
  ok "SSH 키 있음 (~/.ssh/id_ed25519.pub)"
else
  info "SSH 키 생성"
  ssh-keygen -t ed25519 -C "$(git config --global user.email || echo wsl)" -N "" -f "$HOME/.ssh/id_ed25519"
  warn "아래 공개키를 GitHub > Settings > SSH and GPG keys 에 등록하세요:"
  cat "$HOME/.ssh/id_ed25519.pub"
fi

# 7. tmux 마우스 스크롤
grep -qs "set -g mouse on" "$HOME/.tmux.conf" || echo "set -g mouse on" >> "$HOME/.tmux.conf"

# 8. GPU 확인 (있으면)
if command -v nvidia-smi >/dev/null 2>&1; then nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && ok "CUDA passthrough"; else warn "nvidia-smi 없음 (GPU 미사용)"; fi

echo "=== Setup Complete! 터미널을 다시 열어 주세요. ==="
